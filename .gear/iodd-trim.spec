# iodd-trim.spec - TRIM for SSDs in iODD and other USB enclosures,
# packaged for ALT Linux p11 (AltLinux).
#
# NOTE (ASCII header): rpmbuild in ALT checks the beginning of a spec file
# and refuses it ("does not appear to be a specfile") when it contains
# non-ASCII bytes. This English header is therefore kept longer than 1 KiB
# and all detailed comments in Russian follow below it. Do not shorten it
# and do not put Russian text above the line of dashes.
#
# This is an independent program written from scratch. It does the same job
# as the Windows-only freeware IODD TRIM Tool, but contains no code or files
# of it (its licence forbids reverse engineering, so it was not examined).
#
# Two commands: iodd-trim (window, Python and PyQt6) and iodd-trim-cli
# (terminal, Python standard library only). The window runs iodd-trim-cli
# through pkexec for everything that touches a disk.
#
# TRIM is sent as SCSI UNMAP when the USB bridge announces it, otherwise as
# ATA DATA SET MANAGEMENT through ATA PASS-THROUGH (16). Free space is read
# from NTFS, exFAT and FAT32 directly while the partitions are unmounted.
#
# Build: ~/aflinux/git/RPM/build-gear.sh iodd-trim (hasher p11).
# Maintainer notes: README.md in this repository.
# -------------------------------------------------------------------------
# Проверка в виртуальной машине с настоящими командами TRIM в %%check не
# входит (нужны ядро и qemu), порядок в README.md.

Name: iodd-trim
Version: 0.1
Release: alt2
Summary: TRIM for SSDs in iODD and other USB enclosures
License: MIT
Group: System/Configuration/Hardware
Url: https://github.com/antioff/iodd-trim
Packager: antioff <nobody@altlinux.org>
BuildArch: noarch

Source0: %name-%version.tar

BuildRequires(pre): rpm-build-python3
# для %%check: окно и образы дисков
BuildRequires: python3-module-PyQt6 ntfs-3g dosfstools exfatprogs mtools

Requires: python3-module-PyQt6 polkit mount icon-theme-hicolor

%description
iodd-trim tells the SSD inside an iODD or another USB enclosure which
space is free (TRIM), so that writing stays fast and the SSD wears less.
Files stay in place. It works with NTFS, exFAT and FAT32 and also with
bridges that do not announce UNMAP to the kernel, where fstrim fails, if
they pass ATA commands through. The package contains a window (iodd-trim,
Russian) and a terminal program (iodd-trim-cli).

%prep
%setup

%install
install -pDm755 iodd-trim %buildroot%_bindir/iodd-trim
install -pDm755 iodd-trim-cli %buildroot%_bindir/iodd-trim-cli
install -pDm644 data/iodd-trim.desktop %buildroot%_desktopdir/iodd-trim.desktop
install -pDm644 data/iodd-trim.svg %buildroot%_iconsdir/hicolor/scalable/apps/iodd-trim.svg
install -pDm644 data/org.altlinux.iodd-trim.policy \
	%buildroot%_datadir/polkit-1/actions/org.altlinux.iodd-trim.policy

%check
sh tests/check-images.sh iodd-trim-cli
python3 tests/check-gui.py ./iodd-trim

%files
%doc README.md LICENSE
%_bindir/iodd-trim
%_bindir/iodd-trim-cli
%_desktopdir/iodd-trim.desktop
%_iconsdir/hicolor/scalable/apps/iodd-trim.svg
%_datadir/polkit-1/actions/org.altlinux.iodd-trim.policy

%changelog
* Wed Dec 30 2026 antioff <nobody@altlinux.org> 0.1-alt2
- Requires mount: umount is needed by --unmount.

* Wed Dec 30 2026 antioff <nobody@altlinux.org> 0.1-alt1
- Initial build for p11 (AltLinux).
