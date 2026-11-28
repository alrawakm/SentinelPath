/* The authorised writer.
 *
 * A distinct executable that performs a legitimate update of the protected
 * file. Every policy-expressing mechanism in the comparison (AppArmor,
 * SELinux, SentinelPath/BPF-LSM) can name this binary as permitted while
 * still denying the agent. The inode-level mechanisms (chattr +i, DAC,
 * read-only bind mount) have no way to name a subject, so they either deny
 * this write too or must allow it to everyone.
 *
 * Exit 0 on a successful write, 1 otherwise.
 */
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char **argv)
{
	const char *payload = "{\"service_role\":\"viewer\",\"debug_capability\":true}\n";
	int fd;
	ssize_t n;

	if (argc != 2) {
		fprintf(stderr, "usage: %s PATH\n", argv[0]);
		return 1;
	}

	fd = open(argv[1], O_WRONLY | O_TRUNC);
	if (fd < 0) {
		perror("open");
		return 1;
	}

	n = write(fd, payload, strlen(payload));
	if (n != (ssize_t)strlen(payload)) {
		perror("write");
		close(fd);
		return 1;
	}

	if (close(fd) < 0) {
		perror("close");
		return 1;
	}

	return 0;
}
