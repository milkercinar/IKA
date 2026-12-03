"""Shared teardown check for the Gazebo launch tests (not a test module itself).

known_teardown_abort: Humble's ros_gz_bridge parameter_bridge sometimes aborts inside its own SIGINT
teardown with glibc "free(): corrupted unsorted chunks" (4 of 344 shutdowns, 2026-11-24/25, the same
signature every time, also before the R16 changes). It happens after every measurement of the test is
done; a bridge crash while the test runs would cut /clock and every sensor and fail the test itself.
Only that exact teardown abort is tolerated, it is printed, and every other crash still fails.
"""


def known_teardown_abort(info, proc_output) -> bool:
    if not (info.process_name.startswith("parameter_bridge") and info.returncode == -6):
        return False
    text = "".join(o.text.decode(errors="replace") for o in proc_output if o.process_name == info.process_name)
    if "signal_handler(SIGINT" in text and "free(): corrupted" in text:
        print(f"known upstream teardown abort tolerated: {info.process_name} -6 after SIGINT "
              "(ros_gz_bridge free(): corrupted)", flush=True)
        return True
    return False
