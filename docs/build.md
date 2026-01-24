# Build Instructions – GraceForAll

This document explains how to generate executables and installers for **GraceForAll** on both **Linux** and **Windows**.

---

## 1. Generate the Executable / Binary

The first step on any platform is to generate the executable using **PyInstaller**.

### Linux

From the project root:

```bash
pyinstaller dist/linux/main.spec
```

This will generate the Linux binary at:
```bash
dist/linux/GraceForAll
```
### Windows

From the project root (on Windows):

```bash
pyinstaller dist/windows/main.spec
```
This will generate the Windows executable at:

```bash
dist/windows/GraceForAll.exe
```

## 2. Generate the Installer

Once the executable is built, you can generate the installer for each platform.

### Linux – .deb Installer

Linux installers are generated using fpm via the installer.sh script.

#### Step 1: Ensure post-install script is executable

**⚠️ IMPORTANT**
Every time postinst.sh is modified, it must be made executable again.

```bash
chmod +x dist/linux/postinst.sh
```

If this step is skipped, the .deb package will install but permissions and menu entries will not be fixed correctly.

#### Step 2: Run the installer script

```bash
dist/linux/installer.sh
```

This will generate a .deb package, for example:

```bash
graceforall_1.2.0_amd64.deb
```

### Windows – Installer (.exe)

Windows installers are generated using Inno Setup.

#### Step 1: Open the installer script

Open the following file in Inno Setup Compiler:

```bash
dist/windows/installer.iss
```

#### Step 2: Compile the installer

Click Build → Compile (or press Ctrl + F9).

This will generate a Windows installer executable, for example:

```bash
GraceForAll_1.2.0_Setup.exe
```

## Summary

### Build Executable

- Linux: pyinstaller dist/linux/main.spec
- Windows: pyinstaller dist/windows/main.spec

### Build Installer

- Linux: installer.sh (requires chmod +x postinst.sh)
- Windows: installer.iss (Inno Setup)

## Notes

- Linux installers rely on a postinst.sh script to fix permissions and refresh the application menu.
- Always reapply chmod +x postinst.sh after editing it.
- Executables must be generated before building installers.