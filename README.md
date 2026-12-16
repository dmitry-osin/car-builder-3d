# Моя мастерская

Игра для детей 3–6 лет на Godot 4.8 .NET. В коллекции 19 игрушек и 122 шага сборки. [Техническое задание и таблица деталей](docs/SPEC.md).

## Как играть

Начните с велосипеда. Выберите карточку и нажмите на подсвеченную деталь или круг с плюсом. Можно сразу перетащить карточку на цель. Поворот модели работает при движении пальца в мастерской. Стрелки у карточек переключают страницы. После сборки открывается следующая игрушка. Повтор сохраняет прежнюю отметку о прохождении.

Заставка уходит через 1,3 секунды или по первому касанию. В гараже кнопка с шестерёнкой открывает настройки. Громкость музыки и звуков сборки регулируется отдельно. В экономном режиме игра снижает разрешение 3D и отключает сглаживание MSAA. По кнопке «i» взрослый может открыть почту, профиль GitHub или сайт автора. Перед переходом игра запрашивает подтверждение. Профиль хранится в `user://garage.json` с резервной копией `.bak`.

## Запуск на Windows

Нужны редактор Godot 4.8 Mono, .NET SDK 10 и пакеты Godot.NET.Sdk 4.8.0 из NuGet либо каталога GodotSharp/Tools/nupkgs редактора. Можно открыть `project.godot`, собрать проект и нажать F5. В PowerShell из корня проекта доступны те же действия.

```powershell
$godot = 'D:\_Tools\_apps\_dev\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe'
dotnet build CarBuilder.sln
& $godot --headless --path . --import
& $godot --path .
```

## Проверки

```powershell
& $godot --headless --max-fps 180 --path . --script tests/play.gd --quit-after 2500 -- --workshop-test
& $godot --headless --max-fps 180 --path . --script tests/play.gd --quit-after 2500 -- --workshop-test --wide
& $godot --path . --resolution 1600x720 --max-fps 120 --script tests/play.gd --quit-after 4000 -- --workshop-test --shots
& $godot --path . --resolution 1280x573 --max-fps 120 --script tests/edges.gd --quit-after 1500 -- --workshop-test
```

Тест использует события мыши через Viewport, перезапускает сцену и проверяет прогресс. Для теста выделен `.godot/playtest.json`, который сбрасывается при запуске. Успех требует кода 0, строки `PASS all 19 levels`, нужного размера в строке Viewport и отсутствия ошибок. Кадры при `--shots` записываются в `.godot/`. Тесты не проверяют физический сенсор, звук динамика и поведение Android при сворачивании.

В тестовом профиле вместо открытия браузера и почтового клиента проверяются целевые адреса. Тест `edges.gd` требует графического режима. Он имитирует отступ у камеры шириной 124 из 2560 пикселей с каждой стороны по очереди, затем поля сверху и снизу. Проверяет пиксели на краях кадра и доступность кнопок. Ожидается `PASS background and controls`. На физическом устройстве повторите проверку при обеих ориентациях в альбомном режиме.

## Сборка для Android

Отладочный пакет `pro.osin.games.carbuilder.app`, архитектура arm64-v8a. Нужны шаблон экспорта 4.8.stable.mono, Android SDK, JDK и локальный отладочный ключ в конфигурации редактора.

```powershell
New-Item -ItemType Directory -Force build | Out-Null
& $godot --headless --path . --export-debug Android build/Workshop.apk
$tools = "$env:APPDATA/Godot/android-sdk/build-tools/36.1.0"
& "$tools/apksigner.bat" verify --verbose build/Workshop.apk
& "$tools/aapt2.exe" dump xmltree build/Workshop.apk --file AndroidManifest.xml
```

При экспорте сверяйте журнал публикации .NET и наличие `assets/.godot/mono/publish/arm64/CarBuilder.dll` в ZIP-содержимом APK. В этой версии редактора при выходе после импорта и экспорта наблюдалась ошибка чтения `export/android/shutdown_adb_on_exit`. При осмотре манифеста aapt2 предупреждал о ресурсе themed_icon, а старый aapt не распознал строковые значения android:required. Протокол проверки на реальных устройствах приведён в ТЗ. APK предназначен для локального тестирования.

## Модели

Готовые GLB, атлас и каталог в `Art/` входят в репозиторий. Исходная геометрия описана в `tools/models.py`. Для пересборки нужен Blender 5.3 с NumPy. Команда заменяет сгенерированные файлы, затем нужно снова импортировать проект и прогнать проверки.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/models.py
```

## Организация проекта

- `Main.tscn` и `Game/Garage.cs` управляют переходами, раскладкой и жестами.
- `Game/Assembly.cs` и `Game/Profile.cs` содержат правила и сохранение.
- `Game/Stage.cs` управляет ракурсом, проекцией цели и подсветкой.
- `Game/Backdrop.cs`, `Game/Widgets.cs` и `Game/Sound.cs` рисуют мастерскую и воспроизводят сигналы.
- В Development Skills работа CAR-01 охватывает игру, CAR-02 добавляет решение для экспорта .NET.
- CAR-03 обновляет поведение контактов из первого ТЗ, добавляет оформление запуска, музыку и проверку вырезов экрана.

Для пересоздания оригинальных музыкальных циклов используйте `python tools/music.py`, для графики запуска — `& $godot --headless --path . --script tools/icons.gd`. Обе команды заменяют соответствующие ресурсы. После генерации повторите импорт Godot.

Автор — Dmitry Osin · d@osin.pro · github.com/dmitry-osin · osin.app
