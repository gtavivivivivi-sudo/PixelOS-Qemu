$(call inherit-product, device/google/cuttlefish/vsoc_x86_64_only/phone/aosp_cf.mk)
$(call inherit-product, vendor/custom/config/common_full_phone.mk)

PRODUCT_NAME := custom_cf
PRODUCT_DEVICE := vsoc_x86_64_only
PRODUCT_BRAND := google
PRODUCT_MANUFACTURER := Google
PRODUCT_MODEL := Pixel 7 Pro
