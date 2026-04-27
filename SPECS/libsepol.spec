%bcond_with  32bit

Name:           libsepol
Version:        3.8.1
Release:        1%{?dist}
Summary:        Library for working with SELinux security policies
Summary(ru):    Библиотека для работы с политиками безопасности SELinux

License:        LGPL-2.1-or-later
URL:            http://www.selinuxproject.org
Source0:        https://github.com/SELinuxProject/selinux/releases/download/%{version}/%{name}-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

%description
libsepol provides an API for working with SELinux security policies. It is used
to create, modify, and analyze policies and is a core component of the SELinux
userspace libraries.

%description -l ru
libsepol предоставляет API для работы с политиками безопасности SELinux. Она
используется для создания, изменения и анализа политик и является важной частью
пользовательских библиотек SELinux.

%package        utils
Summary:        Utilities for working with SELinux security policies
Summary(ru):    Утилиты для работы с политиками безопасности SELinux
Requires:       %{name} = %{version}-%{release}

%description utils
This subpackage contains utilities for managing and analyzing SELinux security
policies.

%description -l ru utils
Этот подпакет содержит утилиты для управления и анализа политик безопасности
SELinux.

%package        devel
Summary:        Development files for the libsepol library
Summary(ru):    Файлы разработки для библиотеки libsepol
Requires:       %{name} = %{version}-%{release}
Provides:       pkgconfig(libsepol)

%description devel
This subpackage contains header files, the linker symlink, pkg-config data and
other resources required to build software that uses libsepol.

%description -l ru devel
Этот подпакет содержит заголовочные файлы, ссылку для линковщика, данные
pkg-config и другие ресурсы, необходимые для сборки программ, использующих
libsepol.

%package static
Summary: static libraries used to build policy manipulation tools
Requires: %{name}-devel%{?_isa} = %{version}-%{release}
 
%description static
The libsepol-static package contains the static libraries and header files
needed for developing applications that manipulate binary policies. 

%if %{with 32bit}
%package_32bit
%endif

%prep
%autosetup -p1

%build
mkdir -p build64
mkdir -p build32
find . -mindepth 1 -maxdepth 1 ! -name build64 -exec cp -rv {} build64/ \;
find . -mindepth 1 -maxdepth 1 ! -name build32 -exec cp -rv {} build32/ \;

pushd build64
%make_build
popd

%if %{with 32bit}
pushd build32
CC="gcc -m32" CXX="g++ -m32" \
PKG_CONFIG_PATH=/usr/lib32/pkgconfig \
%make_build
popd
%endif

%install
pushd build64
mkdir -p %{buildroot}%{_libdir} \
         %{buildroot}%{_includedir} \
         %{buildroot}%{_bindir} \
         %{buildroot}%{_mandir}/man3 \
         %{buildroot}%{_mandir}/man8
make %{?_smp_mflags} DESTDIR="%{buildroot}" LIBDIR="%{_libdir}" SHLIBDIR="%{_lib}" install
popd

%if %{with 32bit}
pushd build32
mkdir -pv %{buildroot}/usr/lib32
make DESTDIR=$PWD/DESTDIR LIBDIR="/usr/lib32" SHLIBDIR="/usr/lib32" install && \
cp -vr DESTDIR/usr/lib32/* %{buildroot}/usr/lib32 && \
rm -rf DESTDIR
find %{buildroot}/usr/lib32 -type f -name "*.so.*" -print -exec chmod -v 755 {} +
sleep 3
for lib in $(find %{buildroot}/usr/lib32 -type f -name "*.so.*"); do
  if file "$lib" | grep -q "ELF 64-bit"; then
    echo "ERROR: !!!Found a 64-bit library in /usr/lib32: $lib" >&2
    file "$lib" >&2
    exit 1
  fi
done
find %{buildroot}/usr/lib32 -name '*.la' -delete
find %{buildroot}/usr/lib32 -name '*.a' -delete
sed -i 's|^libdir=/usr/lib$|libdir=/usr/lib32|' %{buildroot}/usr/lib32/pkgconfig/libsepol.pc
popd
%endif

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%defattr(-,root,root)
%{_libdir}/libsepol.so.*

%files utils
%defattr(-,root,root)
%{_bindir}/*
%{_mandir}/man8/*

%files static
%{_libdir}/libsepol.a

%files devel
%defattr(-,root,root)
%{_libdir}/libsepol.so
%{_libdir}/pkgconfig/libsepol.pc
%dir %{_includedir}/sepol
%dir %{_includedir}/sepol/policydb
%{_includedir}/sepol/policydb/*.h
%{_includedir}/sepol/*.h
%{_includedir}/sepol/cil/*.h
%{_mandir}/man3/*.3.gz

%if %{with 32bit}
%files_32bit
%endif

%changelog
* Tue Jan 07 2025 NiceOS Team <niceos@ncsgp.ru> - 3.8.1-1
- Initial build for NICE OS
  Первая сборка для НАЙС.ОС
