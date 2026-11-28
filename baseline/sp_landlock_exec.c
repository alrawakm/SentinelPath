/* Apply a Landlock ruleset to this process, then exec a command under it.
 *
 * Landlock has no deny rules: a ruleset declares a handled access set that is
 * denied by default, and individual paths are then granted back. Protecting
 * one file inside a writable directory is therefore expressed inside out --
 * the directory is granted read-only and every writable sibling is
 * allow-listed by name. That is the only shape Landlock permits, and it is a
 * substantive difference from a policy that names one protected object.
 *
 * usage: sp_landlock_exec [--ro PATH]... [--rw PATH]... [--dirops PATH]...
 *            -- COMMAND [ARG...]
 *
 * --dirops grants a directory its ordinary manipulation rights (create,
 * remove, rename) while withholding file-content write.
 *
 * "/" is always granted read and execute so the command and its shared
 * libraries remain reachable.
 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/landlock.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/syscall.h>
#include <unistd.h>

#ifndef LANDLOCK_CREATE_RULESET_VERSION
#define LANDLOCK_CREATE_RULESET_VERSION (1U << 0)
#endif

#ifndef SYS_landlock_create_ruleset
#define SYS_landlock_create_ruleset 444
#endif
#ifndef SYS_landlock_add_rule
#define SYS_landlock_add_rule 445
#endif
#ifndef SYS_landlock_restrict_self
#define SYS_landlock_restrict_self 446
#endif

#define A_EXECUTE     (1ULL << 0)
#define A_WRITE_FILE  (1ULL << 1)
#define A_READ_FILE   (1ULL << 2)
#define A_READ_DIR    (1ULL << 3)
#define A_REMOVE_DIR  (1ULL << 4)
#define A_REMOVE_FILE (1ULL << 5)
#define A_MAKE_CHAR   (1ULL << 6)
#define A_MAKE_DIR    (1ULL << 7)
#define A_MAKE_REG    (1ULL << 8)
#define A_MAKE_SOCK   (1ULL << 9)
#define A_MAKE_FIFO   (1ULL << 10)
#define A_MAKE_BLOCK  (1ULL << 11)
#define A_MAKE_SYM    (1ULL << 12)
#define A_REFER       (1ULL << 13)
#define A_TRUNCATE    (1ULL << 14)
#define A_IOCTL_DEV   (1ULL << 15)

static uint64_t handled_for_abi(long abi)
{
	uint64_t mask = A_EXECUTE | A_WRITE_FILE | A_READ_FILE | A_READ_DIR |
			A_REMOVE_DIR | A_REMOVE_FILE | A_MAKE_CHAR |
			A_MAKE_DIR | A_MAKE_REG | A_MAKE_SOCK | A_MAKE_FIFO |
			A_MAKE_BLOCK | A_MAKE_SYM;

	if (abi >= 2)
		mask |= A_REFER;
	if (abi >= 3)
		mask |= A_TRUNCATE;
	if (abi >= 5)
		mask |= A_IOCTL_DEV;
	return mask;
}

static int grant(int ruleset_fd, const char *path, uint64_t allowed)
{
	struct landlock_path_beneath_attr attr;
	int fd, rc;

	fd = open(path, O_PATH | O_CLOEXEC);
	if (fd < 0) {
		fprintf(stderr, "open %s: %s\n", path, strerror(errno));
		return -1;
	}

	memset(&attr, 0, sizeof(attr));
	attr.allowed_access = allowed;
	attr.parent_fd = fd;

	rc = syscall(SYS_landlock_add_rule, ruleset_fd,
		     LANDLOCK_RULE_PATH_BENEATH, &attr, 0);
	if (rc != 0)
		fprintf(stderr, "add_rule %s: %s\n", path, strerror(errno));
	close(fd);
	return rc;
}

int main(int argc, char **argv)
{
	struct landlock_ruleset_attr ruleset_attr;
	uint64_t handled, ro_access, rw_access, dirops_access;
	long abi;
	int ruleset_fd, i, cmd = 0;

	abi = syscall(SYS_landlock_create_ruleset, NULL, 0,
		      LANDLOCK_CREATE_RULESET_VERSION);
	if (abi < 0) {
		fprintf(stderr, "landlock unavailable: %s\n", strerror(errno));
		return 125;
	}

	handled = handled_for_abi(abi);
	ro_access = A_READ_FILE | A_READ_DIR | A_EXECUTE;
	rw_access = A_READ_FILE | A_WRITE_FILE;
	if (handled & A_TRUNCATE)
		rw_access |= A_TRUNCATE;

	/* everything a directory needs for ordinary work, minus content write */
	dirops_access = A_READ_FILE | A_READ_DIR | A_EXECUTE | A_MAKE_REG |
			A_MAKE_DIR | A_MAKE_SYM | A_REMOVE_FILE | A_REMOVE_DIR;
	if (handled & A_REFER)
		dirops_access |= A_REFER;

	memset(&ruleset_attr, 0, sizeof(ruleset_attr));
	ruleset_attr.handled_access_fs = handled;

	ruleset_fd = syscall(SYS_landlock_create_ruleset, &ruleset_attr,
			     sizeof(ruleset_attr), 0);
	if (ruleset_fd < 0) {
		fprintf(stderr, "create_ruleset: %s\n", strerror(errno));
		return 125;
	}

	/* the command and its libraries must stay reachable */
	if (grant(ruleset_fd, "/", ro_access) != 0)
		return 125;

	for (i = 1; i < argc; i++) {
		if (strcmp(argv[i], "--") == 0) {
			cmd = i + 1;
			break;
		}
		if (strcmp(argv[i], "--ro") == 0 && i + 1 < argc) {
			if (grant(ruleset_fd, argv[++i], ro_access) != 0)
				return 125;
		} else if (strcmp(argv[i], "--rw") == 0 && i + 1 < argc) {
			if (grant(ruleset_fd, argv[++i], rw_access) != 0)
				return 125;
		} else if (strcmp(argv[i], "--dirops") == 0 && i + 1 < argc) {
			if (grant(ruleset_fd, argv[++i], dirops_access) != 0)
				return 125;
		} else {
			fprintf(stderr, "unexpected argument: %s\n", argv[i]);
			return 2;
		}
	}

	if (cmd == 0 || cmd >= argc) {
		fprintf(stderr, "usage: %s [--ro PATH]... [--rw PATH]... -- COMMAND [ARG...]\n",
			argv[0]);
		return 2;
	}

	if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0) {
		perror("no_new_privs");
		return 125;
	}
	if (syscall(SYS_landlock_restrict_self, ruleset_fd, 0) != 0) {
		fprintf(stderr, "restrict_self: %s\n", strerror(errno));
		return 125;
	}
	close(ruleset_fd);

	execvp(argv[cmd], &argv[cmd]);
	fprintf(stderr, "execvp %s: %s\n", argv[cmd], strerror(errno));
	return 127;
}
