# Keep all Flutter classes
-keep class io.flutter.** { *; }

# Keep all plugin classes
-keep class * extends io.flutter.plugin.** { *; }

# Prevent warnings
-dontwarn **
-ignorewarnings
-keep class com.huawei.** { *; }
-dontwarn com.huawei.**