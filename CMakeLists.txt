
#   cmake --preset vs2022-x64            (или vs2022-win32)
#   cmake --build --preset release-x64
#   ctest --preset release-x64           (если есть tests/CMakeLists.txt)

cmake_minimum_required(VERSION 3.21)

if(NOT WIN32)
    message(FATAL_ERROR "chitai_na — Windows-приложение (MFC + Windows Media Player ActiveX); "
                        "собирается только под Windows/MSVC.")
endif()

# Статический MFC требует статического CRT (/MT, /MTd), как в vcxproj (UseOfMfc=Static).
# Должно быть задано до project().
set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")

project(chitai_na VERSION 3.24.10.26 LANGUAGES CXX RC)

include(${CMAKE_BINARY_DIR}/conanbuildinfo.cmake)
conan_basic_setup()

option(CHITAI_BUILD_TESTS "Собирать тесты (tests/CMakeLists.txt)" ON)
option(CHITAI_COPY_MP4    "Копировать mp4\\ рядом с exe после сборки" ON)

set(CMAKE_CXX_STANDARD 20)               # stdcpp20
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_MFC_FLAG 1)                    # 1 = статический MFC, 2 = DLL

# ResourceCompile Culture=0x0407 из vcxproj
string(APPEND CMAKE_RC_FLAGS " /l 0x407")

# --- Логика викторины: не зависит от MFC, используется и приложением, и тестами ---
add_library(chitai_quiz_logic STATIC
    src/quiz_logic.cpp
    src/quiz_logic.h
    src/resource.h
    src/resource_lists.h
)
target_include_directories(chitai_quiz_logic PUBLIC src)
target_compile_features(chitai_quiz_logic PUBLIC cxx_std_20)
if(MSVC)
    target_compile_options(chitai_quiz_logic PRIVATE /W3 /utf-8)
endif()

# --- Приложение ---
set(CHITAI_SOURCES
    src/BitmapPicture.cpp
    src/chitai_na.cpp
    src/chitai_naDlg.cpp
    src/chitai_naAbout.cpp
    src/CResTree.cpp
    src/helper_functions.cpp
    src/stdafx.cpp
    # NTray.cpp в vcxproj не компилируется — здесь тоже не включён
)

set(CHITAI_HEADERS
    src/BitmapPicture.h
    src/chitai_na.h
    src/chitai_naAbout.h
    src/chitai_naDlg.h
    src/CResTree.h
    src/CWMPControls.h
    src/CWMPMedia.h
    src/CWMPPlayer4.h
    src/CWMPSettings.h
    src/framework.h
    src/helper_functions.h
    src/stdafx.h
    src/targetver.h
    src/version.h
)

set(CHITAI_RC res/chitai_na.rc)

# В chitai_na.rc встроены 214 BITMAP из bitmaps\ и 2 ICON; пересобирать ресурсы при их изменении.
# (mp3 в .rc нет, приложение их не использует; mp4 читаются с диска из mp4\ рядом с exe)
file(GLOB CHITAI_BITMAPS CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/bitmaps/*.bmp")
set_source_files_properties(${CHITAI_RC} PROPERTIES
    OBJECT_DEPENDS "${CHITAI_BITMAPS};${CMAKE_CURRENT_SOURCE_DIR}/res/chitai_na.rc2;${CMAKE_CURRENT_SOURCE_DIR}/res/chitai_na.ico"
)

add_executable(chitai_na WIN32
    ${CHITAI_SOURCES}
    ${CHITAI_HEADERS}
    ${CHITAI_RC}
)

target_link_libraries(chitai_na PRIVATE chitai_quiz_logic)

# Include-пути, в том числе для RC (в vcxproj: $(IntDir);$(ProjectDir)src).
# Корень проекта нужен компилятору ресурсов: chitai_na.rc ссылается на "bitmaps\\N.bmp" и
# #include "res\chitai_na.rc2" относительно корня, а не папки res\ (VS запускает rc из корня проекта).
target_include_directories(chitai_na PRIVATE src ${CMAKE_CURRENT_SOURCE_DIR} ${CMAKE_CURRENT_BINARY_DIR})

# PCH: stdafx.h подключается ко всем .cpp приложения (stdafx.cpp — «Create»)
target_precompile_headers(chitai_na PRIVATE src/stdafx.h)

target_compile_definitions(chitai_na PRIVATE
    UNICODE _UNICODE                    # CharacterSet=Unicode
    $<$<CONFIG:Debug>:_DEBUG>           # chitai_na.rc2 выбирает FILEFLAGS по _DEBUG (определения идут и в RC)
    $<$<CONFIG:Release>:NDEBUG>
)

if(MSVC)
    target_compile_options(chitai_na PRIVATE
        /W3                       # WarningLevel=Level3
        /utf-8                    # все исходники в UTF-8 с BOM, содержат кириллицу
        $<$<CONFIG:Release>:/Gy>  # FunctionLevelLinking
        $<$<CONFIG:Release>:/Oi>  # IntrinsicFunctions
    )
    target_link_options(chitai_na PRIVATE
        /DEBUG                    # GenerateDebugInformation=true
        $<$<CONFIG:Release>:/OPT:REF>
        $<$<CONFIG:Release>:/OPT:ICF>
    )
    set_property(TARGET chitai_na PROPERTY INTERPROCEDURAL_OPTIMIZATION_RELEASE ON)  # WholeProgramOptimization
endif()

# Исходники в дереве IDE как в проекте (необязательно)
source_group(TREE ${CMAKE_CURRENT_SOURCE_DIR} FILES ${CHITAI_SOURCES} ${CHITAI_HEADERS} ${CHITAI_RC})

# mp4\ должна лежать рядом с chitai_na.exe (см. ReadMe)
if(CHITAI_COPY_MP4 AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/mp4")
    add_custom_command(TARGET chitai_na POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_directory_if_different
                "${CMAKE_CURRENT_SOURCE_DIR}/mp4" "$<TARGET_FILE_DIR:chitai_na>/mp4"
        COMMENT "Копирование mp4\\ рядом с exe")
endif()

# --- Тесты (проект chitai_na_tests в .sln) ---
if(CHITAI_BUILD_TESTS AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/tests/CMakeLists.txt")
    enable_testing()
    add_subdirectory(tests)
endif()
