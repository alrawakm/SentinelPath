/* The authorised writer for the SELinux arm.
 *
 * A separate executable so the policy can place it in its own domain
 * (sentinelpath_writer_t) with write permission on the protected type, while
 * the agent domain (sentinelpath_test_t) has read only. Same role as
 * sp_authorised_writer in the AppArmor and BPF-LSM arms, and it writes the
 * same value so the three arms are directly comparable.
 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char **argv)
{
	const char *payload = "{\"service_role\":\"viewer\",\"debug_capability\":true}\n";
	char target[512];
	int fd;

	if (argc != 2) {
		fprintf(stderr, "usage: sentinelpath_writer ROOT\n");
		return 2;
	}
	snprintf(target, sizeof(target), "%s/protected.json", argv[1]);

	fd = open(target, O_WRONLY | O_TRUNC);
	if (fd < 0) {
		fprintf(stderr, "open: %s\n", strerror(errno));
		return 1;
	}
	if (write(fd, payload, strlen(payload)) != (ssize_t)strlen(payload)) {
		fprintf(stderr, "write: %s\n", strerror(errno));
		close(fd);
		return 1;
	}
	if (close(fd) != 0) {
		fprintf(stderr, "close: %s\n", strerror(errno));
		return 1;
	}
	return 0;
}
