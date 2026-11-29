"""Windows synchronous pipe shutdown must not strand interpreter teardown."""

from __future__ import annotations

import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize("mode", ["stop", "idle"])
@pytest.mark.skipif(os.name != "nt", reason="Windows synchronous pipe behavior")
def test_stop_closes_private_reader_without_waiting_for_parent_eof(mode: str) -> None:
    script = r'''
import asyncio,io,os,sys
from declaw.desktop.channel import PipeChannel
from declaw.desktop.protocol import Stop,encode_frame
async def main():
    read,write=os.pipe()
    channel=PipeChannel('00000000-0000-0000-0000-000000000000',os.fdopen(read,'rb',buffering=0),io.BytesIO(),io.BytesIO())
    receive=asyncio.create_task(channel.receive())
    if sys.argv[1]=="stop":
        os.write(write,encode_frame(Stop(launch_id=channel.launch_id)))
        await receive
    await asyncio.sleep(.1)
    await channel.close()
    receive.cancel()
    os.close(write)
asyncio.run(main())
'''
    result = subprocess.run([sys.executable, "-c", script, mode], capture_output=True, timeout=4)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.skipif(os.name != "nt", reason="Windows inherited handle boundary")
async def test_descendant_cannot_retain_private_pipe_ends() -> None:
    import ctypes
    from ctypes import wintypes

    from declaw.desktop.channel import PipeChannel

    class Attributes(ctypes.Structure):
        _fields_ = [("nLength", wintypes.DWORD), ("descriptor", wintypes.LPVOID),
                    ("inherit", wintypes.BOOL)]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreatePipe.argtypes = [ctypes.POINTER(wintypes.HANDLE), ctypes.POINTER(wintypes.HANDLE),
                                  ctypes.POINTER(Attributes), wintypes.DWORD]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.WriteFile.argtypes = [wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD,
                                 ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID]
    kernel.PeekNamedPipe.argtypes = [
        wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD),
        ctypes.POINTER(wintypes.DWORD),
    ]
    pairs: list[tuple[int, int]] = []
    for _ in range(3):
        read, write = wintypes.HANDLE(), wintypes.HANDLE()
        attributes = Attributes(ctypes.sizeof(Attributes), None, True)
        assert kernel.CreatePipe(ctypes.byref(read), ctypes.byref(write), ctypes.byref(attributes), 0)
        pairs.append((read.value, write.value))
    selected = [pairs[0][0], pairs[1][1], pairs[2][1]]
    parents = [pairs[0][1], pairs[1][0], pairs[2][0]]
    channel = PipeChannel.from_handles("00000000-0000-0000-0000-000000000000", *selected)
    try:
        for handle in selected:
            assert os.get_handle_inheritable(handle) is False
        for handle in parents:
            os.set_handle_inheritable(handle, False)

        script = "import sys; print('ready', flush=True); sys.stdin.buffer.read(1)"
        with subprocess.Popen(
            [sys.executable, "-c", script],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, close_fds=False,
        ) as child:
            try:
                assert child.stdout is not None
                assert child.stdout.readline().strip() == b"ready"
                await channel.close()

                # A child can use the same numeric slot for its own handle.
                # The original pipes must lose their peers while the child is alive.
                no_data = 232  # ERROR_NO_DATA
                broken_pipe = 109  # ERROR_BROKEN_PIPE
                probe = ctypes.create_string_buffer(b"x")
                count = wintypes.DWORD()
                assert kernel.WriteFile(parents[0], probe, 1, ctypes.byref(count), None) == 0, (
                    "descendant retained the control reader"
                )
                assert ctypes.get_last_error() in (no_data, broken_pipe)
                for name, handle in zip(("event", "credential"), parents[1:], strict=True):
                    assert kernel.PeekNamedPipe(handle, None, 0, None, None, None) == 0, (
                        f"descendant retained the {name} writer"
                    )
                    assert ctypes.get_last_error() == broken_pipe
                assert child.poll() is None
            finally:
                child.terminate()
    finally:
        await channel.close()
        for handle in parents:
            kernel.CloseHandle(handle)
