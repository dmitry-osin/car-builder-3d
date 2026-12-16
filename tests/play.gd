extends SceneTree

const SAVE := "res://.godot/playtest.json"
var app: Node
var levels
var failed := false
var shots := false

func _initialize():
    if not OS.has_feature("editor") or not "--workshop-test" in OS.get_cmdline_user_args():
        push_error("Use the editor and -- --workshop-test")
        quit(2)
        return
    shots = "--shots" in OS.get_cmdline_user_args()
    if DisplayServer.get_name() == "headless":
        root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
        root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE
        root.content_scale_size = Vector2i(1600 if "--wide" in OS.get_cmdline_user_args() else 960,720)
    levels = JSON.parse_string(FileAccess.get_file_as_string("res://Art/catalog.json"))
    for suffix in ["", ".bak", ".tmp"]:
        if FileAccess.file_exists(SAVE + suffix):
            DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE + suffix))
    run.call_deferred()

func check(ok, message):
    if not ok and not failed:
        failed = true
        push_error("FAIL " + message)
        quit(1)

func node(id):
    return app.get_node_or_null("Interface/UI/" + id)

func center(id):
    var n = node(id)
    if n == null:
        check(false, "Missing " + id)
        return Vector2.ZERO
    var p = n.get_global_rect().get_center()
    check(root.get_visible_rect().encloses(n.get_global_rect()), "offscreen " + id)
    return p

func pointer(at, down):
    var e = InputEventMouseButton.new()
    e.position = at
    e.button_index = MOUSE_BUTTON_LEFT
    e.pressed = down
    e.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0
    root.push_input(e,true)

func move(a,b):
    var e = InputEventMouseMotion.new()
    e.position = b
    e.relative = b-a
    e.button_mask = MOUSE_BUTTON_MASK_LEFT
    root.push_input(e,true)

func tap(id):
    var p = center(id)
    pointer(p,true)
    pointer(p,false)
    await process_frame

func shot(label):
    if not shots: return
    await create_timer(.48).timeout
    await RenderingServer.frame_post_draw
    root.get_texture().get_image().save_png("res://.godot/"+label+".png")

func restart():
    if app:
        app.queue_free()
        await process_frame
    app = load("res://Main.tscn").instantiate()
    root.add_child(app)
    await process_frame
    await process_frame
    check(app.has_node("Welcome"),"splash present")
    if shots and not FileAccess.file_exists(SAVE):
        await shot("welcome")
        await create_timer(1.1).timeout
    else:
        var spot = center("Play")
        pointer(spot,true)
        pointer(spot,false)
        await process_frame
    check(not app.has_node("Welcome") and node("Play") != null,"splash dismissed without tapping through")

func saved():
    return JSON.parse_string(FileAccess.get_file_as_string(SAVE))

func speaking(label):
    var voice = app.get_node("Voice")
    return voice.playing and voice.stream.resource_path == "res://Audio/ru/"+label+".wav"

func wait_for_praise(label):
    var deadline = Time.get_ticks_msec() + 4500
    while not speaking(label) and Time.get_ticks_msec() < deadline:
        await process_frame
    check(speaking(label),"praise "+label)

func run():
    await restart()
    var voice = app.get_node("Voice")
    check(not voice.playing and voice.bus=="Voice" and is_equal_approx(voice.volume_linear,.8),"voice default")
    for line in ["Молодец!", "Отличная работа!", "Как здорово получилось!", "Всё готово! Так держать!", "Прекрасно!", "Ура! Вся коллекция собрана!"]:
        check(load("res://Audio/ru/"+line+".wav").get_length()>.3,"praise clip "+line)
    check(node("Fps") == null,"FPS hidden by default")
    check(levels.size()==29 and levels[18].Id=="race" and levels[19].Id=="scooter","catalog order")
    var menu = app.get_node("Music/Menu")
    var music = app.get_node("Music/Build")
    check(menu.playing and not music.playing, "menu music")
    check(menu.stream != music.stream, "two scores")
    for player in [menu, music]:
        check(player.stream.loop_mode == AudioStreamWAV.LOOP_FORWARD, "loop mode")
        check(player.stream.loop_end > player.stream.mix_rate * 30, "track length")
    app.notification(MainLoop.NOTIFICATION_APPLICATION_PAUSED)
    check(menu.stream_paused,"pause music")
    app.notification(MainLoop.NOTIFICATION_APPLICATION_RESUMED)
    check(menu.playing and not menu.stream_paused,"resume music")
    print("Viewport ",root.get_visible_rect())
    check(root.get_visible_rect().size.y == 720,"viewport height")
    await shot("menu")
    await tap("Level1")
    check(speaking(levels[1].Name),"browse locked vehicle")
    await tap("Play")
    check(speaking(levels[0].Name),"back to available vehicle")
    check(node("Play") != null and node("Card0") == null,"locked level")
    await tap("About")
    check(not voice.playing,"cancel on exit")
    check(node("Title").text == "Об авторе","author page")
    check(node("Dedication").text.contains("Миланы"),"dedication")
    await shot("about")
    await tap("GitHub")
    await tap("CancelLink")
    await tap("Website")
    await tap("Back")
    check(not app.has_meta("preview_uri") and node("Email") != null,"cancel leaving game")
    var destinations = {"Email":"mailto:d@osin.pro","GitHub":"https://github.com/dmitry-osin","Website":"https://osin.app"}
    for link in destinations:
        await tap(link)
        check(node("OpenLink") != null and node("GitHub") == null,"link confirmation")
        await tap("OpenLink")
        check(app.get_meta("preview_uri","") == destinations[link],"URI "+link)
    await tap("Back")
    await tap("Settings")
    await tap("ToggleFps")
    check(saved().ShowFps and node("Fps").text.ends_with(" FPS"),"enable FPS")
    await shot("settings")
    for press in 8: await tap("VoiceDown")
    check(not voice.playing and saved().VoiceVolume==0 and menu.playing,"mute just the voice")
    await tap("Back")
    await tap("Play")
    await tap("Card0")
    check(not voice.playing,"silent selection")
    await tap("Home")
    await tap("Settings")
    for press in 7: await tap("VoiceUp")
    check(speaking(levels[0].Name) and is_equal_approx(voice.volume_linear,.7),"preview")
    check(saved().Volume==65 and saved().MusicVolume==40,"independent controls")
    await tap("VolumeDown")
    for press in 4: await tap("MusicDown")
    check(saved().MusicVolume == 0 and not menu.playing and not music.playing,"music off")
    await tap("MusicUp")
    check(menu.playing and saved().MusicVolume == 10,"music on")
    await tap("SpeedUp")
    await tap("Quality")
    check(saved().Volume == 55 and saved().Speed == 125 and not saved().High,"settings")
    await tap("Quality")
    await tap("Back")
    await tap("Play")
    await tap("Card0")
    await create_timer(.48).timeout
    check(node("Fps") != null,"FPS in workshop")
    check(music.playing and not menu.playing and music.volume_linear > 0,"round music")
    await shot("hint")
    var miss = Vector2(135,270)
    pointer(miss,true)
    move(miss,miss+Vector2(70,0))
    pointer(miss+Vector2(70,0),false)
    await tap("Card1")
    check(speaking(levels[0].Parts[1].Name),"select another part")
    var finger = center("Card0")
    pointer(finger,true)
    check(speaking(levels[0].Parts[0].Name),"replace previous voice")
    move(finger,miss)
    pointer(miss,false)
    check(node("Progress").text == "0 / 5" and node("Target").visible,"miss")
    pointer(finger,true)
    move(finger,center("Target"))
    app.notification(MainLoop.NOTIFICATION_APPLICATION_FOCUS_OUT)
    pointer(center("Target"),false)
    app.notification(MainLoop.NOTIFICATION_APPLICATION_FOCUS_IN)
    check(not voice.playing,"discard interrupted speech")
    check(node("Progress").text == "0 / 5","interruption")
    await tap("Home")
    await tap("Level0")
    check(speaking(levels[0].Name),"reselect vehicle")
    await voice.finished
    await tap("Play")
    check(not voice.playing,"no duplicate when starting selected vehicle")
    await tap("Home")
    await tap("Play")
    var steps = 0
    for i in levels.size():
        var vehicle = levels[i]
        check(speaking(vehicle.Name),"start "+vehicle.Name)
        check(node("Title").text==vehicle.Name, "order "+vehicle.Id)
        var count = vehicle.Parts.size()
        for j in count:
            if node("Card"+str(j)) == null: await tap("More")
            var card = "Card"+str(j)
            var thumb = node(card).get_node("Picture").texture
            var atlas = "extra.png" if i>=19 else "cards.png"
            check(thumb.atlas.resource_path.ends_with(atlas),"atlas "+vehicle.Id)
            check(Rect2(Vector2.ZERO,thumb.atlas.get_size()).encloses(thumb.region),"tile "+vehicle.Id)
            if j%2==0:
                await tap(card)
                check(speaking(vehicle.Parts[j].Name),"tap "+vehicle.Parts[j].Name)
                check(node("Hint").text==vehicle.Parts[j].Name,"part name")
                await tap("Target")
            else:
                var a = center(card)
                pointer(a,true)
                await process_frame
                check(speaking(vehicle.Parts[j].Name),"drag "+vehicle.Parts[j].Name)
                var b = center("Target")
                move(a,b)
                pointer(b,false)
                await process_frame
            if failed: return
            check(node("Progress").text == "%d / %d" % [j+1,count],"fit "+vehicle.Id+str(j))
            steps += 1
            if i==0 and j==0:
                await restart()
                check(is_equal_approx(app.get_node("Voice").volume_linear,.7),"voice reload")
                await create_timer(.25).timeout
                check(node("Fps") != null and saved().ShowFps,"FPS reload")
                await tap("Settings")
                await tap("ToggleFps")
                check(node("Fps") == null and not saved().ShowFps,"disable FPS")
                await tap("Back")
                check(is_equal_approx(app.get_node("Music/Menu").volume_linear,.045),"music reload")
                await tap("Play")
                check(node("Progress").text == "1 / 5","restore")
                await tap("Card0")
                check(not node("Target").visible,"duplicate")
        check(node("Next") != null and saved().Done.size() == i+1, "unlock")
        if i==0 or i==levels.size()-1:
            check(speaking(vehicle.Parts[-1].Name),"last part before praise")
            await wait_for_praise("Молодец!" if i==0 else "Ура! Вся коллекция собрана!")
        check((node("Menu") == null) == (i == levels.size()-1), "one garage action on last level")
        print("PASS ", vehicle.Id," ", count)
        if i in [0,3,6,8,10,16] or i>=18: await shot(vehicle.Id)
        if i==0:
            await tap("Again")
            check(node("Progress").text == "0 / 5","replay")
            await tap("Home")
            await tap("Level1")
            await tap("Play")
        elif i==18:
            await restart()
            check(node("Name").text.contains("Самокат") and saved().Done.size()==19,"upgrade from 19")
            await tap("Play")
        else: await tap("Next")
    await restart()
    check(node("Name").text.contains(levels[-1].Name) and saved().Done.size()==levels.size(),"final menu")
    check(steps==188,"total parts")
    var old = FileAccess.open(SAVE,FileAccess.WRITE)
    old.store_string(JSON.stringify({"Version":1,"Volume":0,"MusicVolume":0}))
    old.close()
    await restart()
    await tap("Play")
    check(not app.get_node("Voice").playing,"legacy silent profile")
    if failed: return
    print("PASS all %d levels, %d placements, both gestures, cancel, restart, replay, settings" % [levels.size(),steps])
    app.queue_free()
    await create_timer(.6).timeout
    quit(0)
