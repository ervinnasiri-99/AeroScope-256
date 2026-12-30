CC = gcc
CFLAGS = -O3 -Wall -Wextra -fPIC -shared

all: libdac.so

libdac.so: dac_driver.c
	$(CC) $(CFLAGS) -o libdac.so dac_driver.c

clean:
	rm -f libdac.so
