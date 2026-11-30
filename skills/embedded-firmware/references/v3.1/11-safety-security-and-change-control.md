# Safety, Security and Change Control

Permission levels:
L0 read/analyze; L1 propose; L2 modify approved scope; L3 run approved non-hardware build/tests; L4 hardware operation after separate confirmation naming target and action. Chip erase, option bytes/eFuses, protection bits and bootloader changes require separate confirmation plus recovery plan.

Capture Git status before edits. Never overwrite uncommitted user work. Avoid broad formatting/generated-file churn. Do not delete or clean destructively without approval. Inspect `git diff --check`, `git diff --stat` and full diff. If no Git, make a file-level backup where practical.

Never print credentials/private keys. Do not commit secrets. For actuators/power stages define safe state, interlocks, current/force/temperature limits, emergency stop and failure response. Do not energize hardware during tests without permission. Do not claim certification/compliance without formal evidence.
