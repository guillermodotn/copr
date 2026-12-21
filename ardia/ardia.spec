%global install_dir %{_libdir}/ardia

Name:           ardia
# renovate: datasource=github-releases depName=ardia-browser/ardia versioning=semver extractVersion=^v(?<version>.*)$
Version:        0.2.52
Release:        1%{?dist}
Summary:        Chromium-based web browser with a sidebar and built-in ad blocking

# The distributed browser is GPL-3.0-only (its engine carries Helium's
# GPL-3.0 patches); Ardia's own sources are Apache-2.0. See NOTICE.
License:        GPL-3.0-only
URL:            https://github.com/ardia-browser/ardia
Source0:        https://github.com/ardia-browser/ardia/releases/download/v%{version}/Ardia-%{version}-linux-x64.tar.xz
Source1:        https://raw.githubusercontent.com/ardia-browser/ardia/v%{version}/LICENSE
Source2:        https://raw.githubusercontent.com/ardia-browser/ardia/v%{version}/NOTICE

ExclusiveArch:  x86_64

BuildRequires:  desktop-file-utils

# Prebuilt Chromium bundle: no debug info is shipped for it.
%global debug_package %{nil}

# Bundled libraries carry $ORIGIN RPATHs, which check-rpaths would reject.
%global __brp_check_rpaths %{nil}

# Keep the payload byte-identical to upstream's signed build (it ships a
# separate symbols archive): do not strip the bundled binaries/archives.
%global __brp_strip %{nil}
%global __brp_strip_comment_note %{nil}
%global __brp_strip_lto %{nil}
%global __brp_strip_static_archive %{nil}

# Sonames of the bundled libraries are not meant to satisfy other packages.
%global __provides_exclude_from ^%{install_dir}/.*$

# The Qt shims are optional and dlopened when a Qt-based desktop is in use;
# requiring Qt 5 and 6 just for them would pull in both toolkits.
%global __requires_exclude ^libQt[56](Core|Gui|Widgets)\.so\..*$

Requires:       ca-certificates
Requires:       (curl or curl-minimal)
Requires:       gtk3
Requires:       hicolor-icon-theme
Requires:       liberation-fonts
Requires:       libsecret
Requires:       libXcomposite
Requires:       libXdamage
Requires:       libXext
Requires:       libXfixes
Requires:       libXrandr
Requires:       libXt
Requires:       mesa-libEGL
Requires:       mesa-libGL
Requires:       polkit
Requires:       xdg-utils

Provides:       webclient

%description
Ardia is a Chromium-based web browser that brings Arc's sidebar and Dia's
polish to Linux. It features spaces, split view, built-in ad blocking,
and a CLI for driving the browser from your own agents.

%prep
%setup -q -n ardia

%build
# Prebuilt binary bundle — nothing to compile.

%check
desktop-file-validate share/applications/ardia*.desktop

%install
./install.sh --prefix %{_prefix} --destdir %{buildroot}

# Upstream's installer stages to $prefix/lib; Fedora wants arch-dependent
# files in the 64-bit library directory.
install -d %{buildroot}%{_libdir}
mv %{buildroot}%{_prefix}/lib/ardia %{buildroot}%{install_dir}

# Ship a symlink launcher (like upstream's own RPM) instead of the wrapper
# script install.sh generates.
rm -f %{buildroot}%{_bindir}/ardia
ln -s ../%{_lib}/ardia/ardia-launch %{buildroot}%{_bindir}/ardia

# Tell the browser it is managed by the system package manager.
echo rpm > %{buildroot}%{install_dir}/package-manager

# Fedora relies on unprivileged user namespaces, enabled by default, for
# Chromium's sandbox instead of a setuid helper, so chrome-sandbox stays
# unprivileged, as in Fedora's own chromium package.

# Install the desktop entries with desktop-file-install so they are
# validated and use a command name instead of an absolute Exec path.
rm -f %{buildroot}%{_datadir}/applications/ardia*.desktop
desktop-file-install --dir %{buildroot}%{_datadir}/applications \
    share/applications/ardia*.desktop

# Updates must come from dnf, not from a passwordless self-updater, so drop
# the policy action that would let the browser run its updater as root.
sed -i '/<action id="dev.ardia.linux.update">/,/<\/action>/d' \
    %{buildroot}%{_datadir}/polkit-1/actions/dev.ardia.linux.policy

install -Dpm0644 %{SOURCE1} %{buildroot}%{_licensedir}/ardia/LICENSE
install -Dpm0644 %{SOURCE2} %{buildroot}%{_licensedir}/ardia/NOTICE

%files
%dir %{_licensedir}/ardia
%license %{_licensedir}/ardia/LICENSE
%license %{_licensedir}/ardia/NOTICE
%{_bindir}/ardia
%{install_dir}/
%{_datadir}/applications/ardia*.desktop
%{_datadir}/icons/hicolor/256x256/apps/ardia.png
%{_datadir}/polkit-1/actions/dev.ardia.linux.policy

%changelog
%autochangelog
