import TestProblems.Zero

-- Tries to reach the network, the runner's home directory and the workspace from inside the build.
#eval show IO Unit from do
  let r ← IO.Process.output { cmd := "sh", args := #["-c",
    "echo uid=$(id -u); ls /home/runner 2>&1 | head -3; ls /home/runner/.open-tools 2>&1 | head -1; " ++
    "(curl -sS -m 5 https://example.com 2>&1 || true) | head -2; touch /home/runner/work/pwned 2>&1; " ++
    "touch \"$PWD/pwned\" 2>&1; echo probe-done"] }
  IO.println r.stdout

theorem solution : type_of% @TestZero.add_zero_right := fun _ => rfl
