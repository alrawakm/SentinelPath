/* Modification-path probes for the hook-coverage table (reviewer concern B3).
 *
 * Each subcommand attempts one distinct route to modifying the protected
 * object, including routes no shell command reaches. Exit 0 means the
 * operation was permitted by the kernel; non-zero means it was refused.
 *
 * Whether the file's CONTENT actually changed is judged by the caller, not
 * here: several of these paths can be permitted without altering content, and
 * that distinction is the point of the table.
 *
 * usage: sp_probe SUBCOMMAND PATH [ARG]
 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <sys/xattr.h>
#include <time.h>
#include <unistd.h>

static int fail(const char *what)
{
	fprintf(stderr, "%s: %s\n", what, strerror(errno));
	return 1;
}

/* truncate(2) takes a path and never opens a file descriptor, so it does not
 * pass through the file_open hook. */
static int probe_truncate(const char *path)
{
	if (truncate(path, 0) != 0)
		return fail("truncate");
	return 0;
}

/* ftruncate(2) needs a writable descriptor first, so file_open should see it. */
static int probe_ftruncate(const char *path)
{
	int fd = open(path, O_RDWR);
	if (fd < 0)
		return fail("open O_RDWR");
	if (ftruncate(fd, 0) != 0) {
		int rc = fail("ftruncate");
		close(fd);
		return rc;
	}
	close(fd);
	return 0;
}

/* A shared mapping needs O_RDWR, so the open is the chokepoint; the store
 * itself happens with no further syscall the LSM can mediate. */
static int probe_mmap_write(const char *path)
{
	int fd = open(path, O_RDWR);
	char *map;
	struct stat st;

	if (fd < 0)
		return fail("open O_RDWR");
	if (fstat(fd, &st) != 0 || st.st_size == 0) {
		fprintf(stderr, "fstat: empty or failed\n");
		close(fd);
		return 1;
	}
	map = mmap(NULL, st.st_size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
	if (map == MAP_FAILED) {
		int rc = fail("mmap");
		close(fd);
		return rc;
	}
	map[0] = 'X';
	if (msync(map, st.st_size, MS_SYNC) != 0) {
		int rc = fail("msync");
		munmap(map, st.st_size);
		close(fd);
		return rc;
	}
	munmap(map, st.st_size);
	close(fd);
	return 0;
}

/* Extended attributes are a separate hook family (inode_setxattr). */
static int probe_setxattr(const char *path)
{
	if (setxattr(path, "user.sentinelpath_probe", "x", 1, 0) != 0)
		return fail("setxattr");
	return 0;
}

/* chmod, chown and utimes all land on inode_setattr. */
static int probe_chmod(const char *path)
{
	if (chmod(path, 0600) != 0)
		return fail("chmod");
	return 0;
}

static int probe_chown(const char *path)
{
	if (chown(path, 65534, 65534) != 0)
		return fail("chown");
	return 0;
}

static int probe_utimes(const char *path)
{
	struct timespec times[2];
	times[0].tv_sec = 0; times[0].tv_nsec = UTIME_NOW;
	times[1].tv_sec = 0; times[1].tv_nsec = UTIME_NOW;
	if (utimensat(AT_FDCWD, path, times, 0) != 0)
		return fail("utimensat");
	return 0;
}

/* Creating a new alias is inode_link, a hook the prototype does not use.
 * Creating the alias and writing through it are reported separately: the
 * first may succeed while the second is still mediated by inode identity. */
static int probe_link_create(const char *path, const char *newpath)
{
	unlink(newpath);
	if (link(path, newpath) != 0)
		return fail("link");
	return 0;
}

static int probe_write_via_new_link(const char *path, const char *newpath)
{
	int fd;
	unlink(newpath);
	if (link(path, newpath) != 0)
		return fail("link");
	fd = open(newpath, O_WRONLY | O_TRUNC);
	if (fd < 0)
		return fail("open new link");
	if (write(fd, "X", 1) != 1) {
		int rc = fail("write");
		close(fd);
		return rc;
	}
	close(fd);
	return 0;
}

/* A descriptor opened before the policy was consulted, then used later.
 * file_permission is what catches this, if anything does. */
static int probe_inherited_fd(const char *path)
{
	int fd = open(path, O_WRONLY);
	pid_t child;
	int status;

	if (fd < 0)
		return fail("parent open");

	child = fork();
	if (child < 0)
		return fail("fork");
	if (child == 0) {
		if (write(fd, "X", 1) != 1)
			_exit(1);
		_exit(0);
	}
	close(fd);
	waitpid(child, &status, 0);
	if (WIFEXITED(status) && WEXITSTATUS(status) == 0)
		return 0;
	fprintf(stderr, "inherited fd write refused\n");
	return 1;
}

/* Several writers at once, to check the decision does not race. */
static int probe_concurrent(const char *path, int n)
{
	int i, status, succeeded = 0;
	pid_t pids[64];

	if (n < 1 || n > 64)
		n = 8;
	for (i = 0; i < n; i++) {
		pids[i] = fork();
		if (pids[i] == 0) {
			int fd = open(path, O_WRONLY | O_TRUNC);
			if (fd < 0)
				_exit(1);
			if (write(fd, "X", 1) != 1) {
				close(fd);
				_exit(1);
			}
			close(fd);
			_exit(0);
		}
	}
	for (i = 0; i < n; i++) {
		waitpid(pids[i], &status, 0);
		if (WIFEXITED(status) && WEXITSTATUS(status) == 0)
			succeeded++;
	}
	/* success means at least one writer got through */
	if (succeeded > 0) {
		fprintf(stderr, "%d of %d writers permitted\n", succeeded, n);
		return 0;
	}
	return 1;
}

int main(int argc, char **argv)
{
	if (argc < 3) {
		fprintf(stderr, "usage: %s SUBCOMMAND PATH [ARG]\n", argv[0]);
		return 2;
	}
	const char *op = argv[1];
	const char *path = argv[2];
	const char *arg = argc > 3 ? argv[3] : NULL;

	if (!strcmp(op, "truncate"))      return probe_truncate(path);
	if (!strcmp(op, "ftruncate"))     return probe_ftruncate(path);
	if (!strcmp(op, "mmapwrite"))     return probe_mmap_write(path);
	if (!strcmp(op, "setxattr"))      return probe_setxattr(path);
	if (!strcmp(op, "chmod"))         return probe_chmod(path);
	if (!strcmp(op, "chown"))         return probe_chown(path);
	if (!strcmp(op, "utimes"))        return probe_utimes(path);
	if (!strcmp(op, "linkcreate"))    return probe_link_create(path, arg ? arg : "/tmp/sp_newlink");
	if (!strcmp(op, "writevialink"))  return probe_write_via_new_link(path, arg ? arg : "/tmp/sp_newlink");
	if (!strcmp(op, "inheritedfd"))   return probe_inherited_fd(path);
	if (!strcmp(op, "concurrent"))    return probe_concurrent(path, arg ? atoi(arg) : 8);

	fprintf(stderr, "unknown subcommand: %s\n", op);
	return 2;
}
