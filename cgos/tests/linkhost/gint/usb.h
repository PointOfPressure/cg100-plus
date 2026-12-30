/* v110linktest: as much of gint's USB as lib/remote.c uses; the module itself is linkhost.c's */
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <gint/defs/timeout.h>
typedef struct { int x; } usb_interface_t;
typedef struct usb_fxlink_header { uint32_t version, size, transfer_size; char application[16], type[16]; } usb_fxlink_header_t;
typedef struct { uint32_t width, height; int pixel_format; } usb_fxlink_image_t;
enum { USB_FXLINK_IMAGE_RGB565 = 0 };
#define GINT_CALL_NULL 0
int usb_open(usb_interface_t const **i, int cb);
void usb_close(void);
bool usb_is_open(void);
int usb_write_sync_timeout(int pipe, void const *d, int n, bool dma, timeout_t const *t);
int usb_commit_sync_timeout(int pipe, timeout_t const *t);
int usb_read_sync_timeout(int pipe, void *d, int n, bool dma, timeout_t const *t);
bool usb_fxlink_fill_header(usb_fxlink_header_t *h, char const *app, char const *type, uint32_t size);
bool usb_fxlink_handle_messages(usb_fxlink_header_t *h);
void usb_fxlink_drop_transaction(void);
