# Copilot instructions

## Stage server sync

After any change to this repository (committed or not), run `./sync-stage-server.sh`
from the repository root to mirror it to the stage script server
(`dcloud@198.18.128.50:~/ansible-swim-as-code`, SSH key
`~/.ssh/script_server_ed25519`). Confirm it succeeded before reporting the work
as done. A local `post-commit` hook also runs it after every commit.
