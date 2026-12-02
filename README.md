# SCADASYSGROUP19
CYSE Senior Design Project Group 19 (SCADA System Project)

This github repo's purpose is to create the app for enclaves, specifically the computers, to exchange data with each other. To prevent version issues, all enclaves run the same single repo.

==== INSTALLMENT OF GIT TO ISOLATED NETWORK: =====
With an USB drive, git clone to the USB/ or use a ZIP
(However, first test with laptops)

==== Simulator Mod and Real Mode ====
For testing and running locally at home, there's going to be two modes, a simulator mode and a "real" mode (for campus setup).
  > How to toggle between it: Go to

==== What each file does ====  
README: explains the project, how to install, switch between simulator and supervisor mode, etc.  
requirements: just explain which pymodbus version used.  
resources: helpful guides how to use pymodbus  
gitignore: ignore the following file/folder: __pychache__/, .vscode/  
config: one single place for the IP port, addresses, and where you'll switch modes.  
test_plc.py: start fake plc's, with port 5021-24, do what enclaves are available to supervisory
supervisory.py: receive all packets from enclaves and display their status. Also used to start/end enclaves that are available.

