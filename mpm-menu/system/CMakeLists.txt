# SYSTEM.g3a: writes mpm.cfg for the menu (../mailbox.h). Build: ../../build.sh mpm-menu/system
cmake_minimum_required(VERSION 3.15)
project(MpmSystem VERSION 0.1 LANGUAGES C ASM)
include(${CMAKE_CURRENT_SOURCE_DIR}/../../lib/cg100.cmake)

cg100_addin(TARGET mpmsystem FILE "SYSTEM.g3a" NAME "System"
  ICON_UNS assets/icon.png ICON_SEL assets/icon.png
  SOURCES src/main.c)
target_include_directories(mpmsystem PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/..)
