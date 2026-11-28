#include <tunables/global>

# The authorised writer, confined by its own profile.
#
# This is how AppArmor expresses a subject: the agent's profile denies the
# write, this profile permits it, and the two run the same operation on the
# same inode with different outcomes. The inode-level mechanisms in the
# comparison (chattr +i, DAC mode bits, a read-only bind mount) cannot make
# this distinction at all, because they bind the object and name no subject.
profile sentinelpath-authorised-writer flags=(attach_disconnected,mediate_deleted) {
  #include <abstractions/base>

  /usr/local/bin/sp_authorised_writer ix,

  /tmp/sentinelpath_apparmor_trials/ r,
  /tmp/sentinelpath_apparmor_trials/** rwkl,
}
