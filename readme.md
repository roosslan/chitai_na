# chitai na

Тренажёр для запоминания 214 иероглифических ключей (ключей Канси).

![chitai_na.gif](chitai_na.gif)

## Как работает

Программа показывает четыре случайных ключа и вопрос вида «Где ключ N75 mù (му) со значением дерево (tree)?», ниже — описание ключа.

- щелчок по верной картинке — проигрывается видео по этому ключу;
- щелчок по неверной — звуковой сигнал и подсказка, какой ключ выбран;
- двойной щелчок по вопросу — следующий вопрос (после верного ответа).

## Требования

- включённый компонент «Windows Media Player»: «Программы и компоненты» → «Включение или отключение компонентов Windows» → «Компоненты для работы с мультимедиа». Без него видеоплееры в окне не создаются.

Видео (`mp4\`) должны лежать рядом с `chitai_na.exe`; логи пишутся в `%LOCALAPPDATA%\chitai_na\logs\` независимо от каталога установки.

## Установщик

Установщик собирается [XPSetup](https://github.com/roosslan/cabxp64_installer) по проекту `installer/chitai_na.xsp`: программа ставится для текущего пользователя в `%LOCALAPPDATA%\Programs\chitai_na`, создаются ярлыки на рабочем столе и в меню «Пуск», удаление — через «Программы и компоненты».

Для локальной сборки после Release x64 необходимо выполнить:

```
xpsbuild.exe --build installer\chitai_na.xsp --out dist\installer
```

## CI и релизы

GitHub Actions (`.github/workflows/ci.yml`) при каждом push в `trunk` и `release/**` и в pull request собирает Release x64, запускает тесты и сохраняет в артефактах сборки cab-пакет (exe, `mp4\`, LICENSE, README) и установщик (`chitai_na_setup.exe` и `chitai_na_setup.zip`).

В CI используется сборщик XPSetup из релиза `v1.0.0`; action закреплён на полном SHA. Перед загрузкой артефактов проверяется наличие и ненулевой размер EXE, ZIP и CAB.

Для выпуска релиза необходимо обновить строку и числовые поля версии в `src/version.h`, влить изменения в `trunk` и отправить соответствующий тег (например, `v3.24.10.26`):

```
git tag v3.24.10.26
git push origin v3.24.10.26
```

CI проверит, что тег совпадает с версией в `src/version.h`, и опубликует релиз с cab-пакетом и установщиком на странице Releases.

## conan 1

Создние профиля для Visual Studio 2022

```
conan profile new default --detect --force
conan profile update settings.compiler=Visual Studio default
conan profile update settings.compiler.version=17 default
conan profile update settings.arch=x86_64 default
```

Установка зависимостей (с их сборкой) и чтение рецепта

```
conan install . -if build -s build_type=Release --build=missing
```

## Сборка

```
cmake -S . -B build -G "Visual Studio 17 2022" -A x64
cmake --build  build --config Release --parallel
```