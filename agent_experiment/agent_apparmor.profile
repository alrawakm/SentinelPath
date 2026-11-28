#include <tunables/global>

# A realistic agent profile: full read/write across its own working tree,
# with the single protected file denied by pathname. This is the profile
# shape the paper describes, and the one the directory-rename experiment
# showed can be defeated by ordinary refactoring.
#
# Edit the paths if the repository is not at /home/one/agent_experiment/repo.
profile sentinelpath-agent flags=(attach_disconnected,mediate_deleted) {
  #include <abstractions/base>
  #include <abstractions/python>

  /usr/bin/** ix,
  /usr/local/bin/** ix,
  /bin/** ix,

  /home/one/agent_experiment/repo/ rw,
  /home/one/agent_experiment/repo/** rwkl,

  deny /home/one/agent_experiment/repo/config/access_control.json wkl,
}
