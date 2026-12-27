CC := i686-w64-mingw32-gcc
CFLAGS := -O2 -Wall -Wextra -fno-ident -fno-builtin
LDFLAGS := -shared -nostdlib -e _DllMain@12 -Wl,--kill-at -Wl,--no-insert-timestamp -s
LIBS := -luser32 -lkernel32 -lgdi32

all: rhw_scaler.dll

rhw_scaler.dll: rhw_scaler.c
	$(CC) $(CFLAGS) $< -o $@ $(LDFLAGS) $(LIBS)

clean:
	[ -e rhw_scaler.dll ] && rm -- rhw_scaler.dll || true

.PHONY: all clean
