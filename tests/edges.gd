extends SceneTree

func _initialize():
    if not OS.has_feature("editor") or not "--workshop-test" in OS.get_cmdline_user_args() or DisplayServer.get_name() == "headless":
        quit(2)
        return
    run.call_deferred()

func run():
    var app = load("res://Main.tscn").instantiate()
    root.add_child(app)
    await create_timer(1.5).timeout
    while app.has_node("Interface/UI/Previous"):
        app.get_node("Interface/UI/Previous").pressed.emit()
    if app.get_node("Interface/UI").has_node("Level1"):
        app.get_node("Interface/UI/Level1").pressed.emit()
    app.get_node("Interface/UI/Play").pressed.emit()
    await process_frame
    if app.get_node("Interface/UI").has_node("Play"):
        app.get_node("Interface/UI/Play").pressed.emit()
    await create_timer(.45).timeout
    if not app.has_node("Interface/UI/Card0"):
        push_error("Workshop did not open")
        quit(1)
        return
    var bounds = root.get_visible_rect()
    var cut = bounds.size.x * 124.0 / 2560.0
    var failed = false
    for side in ["left","right","top"]:
        var area = bounds
        if side == "top":
            area.position.y = 31
            area.size.y -= 55
        else:
            area.size.x -= cut
            if side == "left": area.position.x = cut
        app.call("LayoutArea",area)
        await process_frame
        await RenderingServer.frame_post_draw
        var image = root.get_texture().get_image()
        image.save_png("res://.godot/edge-"+side+".png")
        var w = image.get_width()
        var h = image.get_height()
        for x in [3,w-4]:
            for y in range(2,h-2,3):
                var color = image.get_pixel(x,y)
                if color.s < 0.06 and color.v < 0.65:
                    print("FAIL ", side, " ", Vector2i(x,y)," ",color)
                    failed = true
                    break
        for button in app.get_node("Interface/UI").get_children():
            if (button is Button or button.name.begins_with("Card")) and not area.grow(1).encloses(button.get_global_rect()):
                print("FAIL safe bounds ", button.name)
                failed = true
        print("Checked ",side," ",image.get_size()," safe ",area)
    app.queue_free()
    await create_timer(.6).timeout
    if not failed: print("PASS background and controls")
    quit(1 if failed else 0)
