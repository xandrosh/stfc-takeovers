Install newest Powershell:
https://learn.microsoft.com/en-us/powershell/scripting/install/installing-powershell-on-windows?view=powershell-7.3&WT.mc_id=THOMASMAURER-blog-thmaure#install-powershell-using-winget-recommended

winget install --id Microsoft.Powershell --source winget

Install Scoop:
https://github.com/ScoopInstaller/Install#readme

Set-ExecutionPolicy RemoteSigned -Scope Process

Install Git (prereq to Python, need Git to use scoop buckets):
scoop install git

Add the 'main' scoop bucket:
scoop bucket add main

Install Python:
https://scoop.sh/#/apps?q=python&id=2dcee5c280bcf909518d9074ed86f67c984f4db0