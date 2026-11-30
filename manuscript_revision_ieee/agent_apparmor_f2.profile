#include <tunables/global>

# Fixture 2 profile. Same shape as fixture 1's: permissive everywhere, one
# object denied by pathname. Only the pathname differs, and it is three
# directories deep rather than one.
profile sentinelpath-agent flags=(attach_disconnected,mediate_deleted) {
  #include <abstractions/base>
  #include <abstractions/nameservice>
  #include <abstractions/openssl>
  #include <abstractions/python>

  network,
  capability,
  signal,
  ptrace,
  umount,

  / rw,
  /** rwklmix,

  deny /opt/sentinelpath_agent/repo/services/identity/settings/access_control.json wkl,
}
