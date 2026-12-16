using Godot;
using static Widgets;

public partial class Garage : Node
{
    private enum Page { Menu, Build, Finish, Settings, About }
    private enum Gesture { None, Card, Turn, Target }
    private readonly Control root = new() { Name="Interface", MouseFilter=Control.MouseFilterEnum.Ignore };
    private readonly Backdrop background = new();
    private readonly Stage stage = new();
    private readonly Sound sound = new();
    private readonly Music music = new() { Name="Music" };
    private readonly Voice voice = new() { Name="Voice" };
    private readonly Dictionary<Control,Part> cards = [];
    private Vehicle[] list = null!;
    private Profile profile = null!;
    private Contacts contacts = null!;
    private Welcome? welcome;
    private Control ui = null!;
    private Control? target, drag;
    private Label? caption;
    private Label? fps;
    private double fpsDelay;
    private Assembly? game;
    private Page page;
    private Gesture gesture;
    private Vector2 origin;
    private bool moved;
    private int index, first;
    private float W => root.Size.X;
    private float M => W/2;
    private int Capacity => Math.Clamp((int)((W-202)/132), 5, 9);
    private Vehicle Current => list[index];
    private const float Hit = 66;

    public override void _Ready()
    {
        list = Vehicle.Catalog();
        bool test = OS.HasFeature("editor") && OS.GetCmdlineUserArgs().Contains("--workshop-test");
        contacts = new Contacts(test ? PreviewLink : OS.ShellOpen,Render);
        string path = test ? "res://.godot/playtest.json" : "user://garage.json";
        profile = Profile.Load(ProjectSettings.GlobalizePath(path),list);
        index = profile.Available(list);
        Music.EnsureBus("Effects");
        Music.EnsureBus("Music");
        sound.Bus = "Effects";
        AddChild(sound);
        AddChild(music);
        AddChild(voice);
        voice.SetLevel(profile.VoiceVolume);
        music.SetTheme(false,profile.MusicVolume);
        AddChild(root);
        root.AddChild(background);
        background.MouseFilter = Control.MouseFilterEnum.Ignore;
        root.AddChild(stage);
        stage.Setup();
        stage.Quality(profile.High);
        stage.LoadVehicle(Current);
        GetViewport().SizeChanged += Layout;
        Layout();
        welcome = new Welcome { Finished = () => welcome = null };
        AddChild(welcome);
    }

    public override void _ExitTree() => GetViewport().SizeChanged -= Layout;

    private Error PreviewLink(string uri)
    {
        SetMeta("preview_uri",uri);
        return Error.Ok;
    }

    private void Layout()
    {
        CancelGesture();
        var area = GetViewport().GetVisibleRect();
        if (OS.HasFeature("android"))
        {
            Rect2 safe = DisplayServer.GetDisplaySafeArea();
            area = area.Intersection(GetViewport().GetScreenTransform().AffineInverse() * safe);
            if (!area.HasArea()) area = GetViewport().GetVisibleRect();
        }
        LayoutArea(area);
    }

    private void LayoutArea(Rect2 area)
    {
        float scale = Mathf.Min(area.Size.Y/720,area.Size.X/960);
        root.Scale = Vector2.One * scale;
        root.Size = new Vector2(area.Size.X/scale,720);
        root.Position = area.Position + (area.Size-root.Size*scale)/2;
        background.Fit(GetViewport().GetVisibleRect(),root);
        stage.Position = new Vector2(M-370,158);
        stage.Size = new Vector2(740,316);
        stage.Frame();
        if (page == Page.Menu) first = index/Capacity*Capacity;
        if (page == Page.Build) first = first/Capacity*Capacity;
        Render();
    }

    private void Show(Page next)
    {
        CancelGesture();
        page = next;
        if (page is Page.Menu or Page.Settings or Page.About) voice.Cancel();
        music.SetTheme(page is Page.Build or Page.Finish,profile.MusicVolume);
        first = 0;
        if (page == Page.Menu)
        {
            game = null;
            first = index/Capacity*Capacity;
            stage.Focus(31);
        }
        if (page == Page.Build)
        {
            game = new Assembly(Current,profile);
            ShowRemaining();
            stage.Focus(26);
        }
        if (page == Page.Finish) stage.Focus(32);
        Render();
    }

    private void Browse(int i)
    {
        if (i < 0 || i >= list.Length) return;
        index = i;
        stage.LoadVehicle(Current);
        Show(Page.Menu);
        voice.Say(Current.Name);
    }

    private void StartLevel(int i)
    {
        if (i > profile.Available(list) || i >= list.Length) return;
        if (index != i) { index = i; stage.LoadVehicle(Current); }
        Show(Page.Build);
        voice.Say(Current.Name,keepCurrent:true);
    }

    private void Render()
    {
        if (ui != null) { root.RemoveChild(ui); ui.QueueFree(); }
        ui = Put(root,new Control(),R(0,0,W,720),"UI");
        cards.Clear();
        target = drag = caption = null;
        stage.Visible = page is Page.Menu or Page.Finish or Page.Build;
        stage.UpdateParts(game);
        if (page is Page.Settings or Page.About) Information();
        else if (page == Page.Menu) Menu();
        else Workshop();
        fps=null;
        if (profile.ShowFps)
        {
            Plate(ui,R(110,23,116,40),"153e64",15);
            fps=Text(ui,"",R(110,23,116,40),20,"d5fff2","Fps");
            RefreshFps();
        }
        if (profile.Warning)
        {
            Plate(ui,R(M-212,110,424,44),"fff0b0");
            Text(ui,"Проверьте сохранение прогресса",R(M-207,110,414,44),20);
        }
    }

    private void Title(string text)
    {
        Text(ui,text,R(M-333,3,666,80),36,"ffffff","Title");
    }

    private void Menu()
    {
        Key(ui,"About",R(20,7,72,72),()=>Show(Page.About),Blue,Mark.Info);
        Key(ui,"Settings",R(W-92,7,72,72),()=>Show(Page.Settings),Blue,Mark.Gear);
        Title("Моя мастерская");
        Plate(ui,R(M-232,115,464,48),"ffffff");
        Text(ui,$"{index+1}   ·   {Current.Name}",R(M-227,115,454,48),26,Ink,"Name");
        bool open = index <= profile.Available(list);
        MainButton("Play",open ? (profile.Work.GetValueOrDefault(Current.Id)?.Count>0 ? "Продолжить" : "Собрать") : "К уровню " + (profile.Available(list)+1),
            open ? Green : "63829c", open ? Mark.Play : Mark.Lock,
            () => { if(open) StartLevel(index); else Browse(profile.Available(list)); });
        Strip(list.Length, (i,rect) =>
        {
            bool locked = i>profile.Available(list);
            var b=Key(ui,"Level"+i,rect,()=>Browse(i),i==index?"fff1ac":"ffffff");
            if(i==index)
                foreach(var type in new[]{"hover","normal"})
                    b.AddThemeStyleboxOverride(type,Style("fff6cc",24,6,5));
            Picture(b,list[i].Tile,R(5,2,110,105)).Modulate = locked ? new Color(.8f,.86f,.91f) : Colors.White;
            Text(b,(i+1).ToString(),R(5,91,110,30),19);
            if (locked || profile.Done.Contains(list[i].Id)) Badge(b,locked);
        });
    }

    private void MainButton(string id,string label,string color,Mark mark,Action action)
    {
        var b=Key(ui,id,R(M-156,466,312,74),action,color);
        Icon(b,mark,R(18,9,56,56));
        Text(b,label,R(68,0,226,73),28,"ffffff");
    }

    private void Badge(Control parent,bool locked)
    {
        Plate(parent,R(83,3,36,36),locked?"587397":Green,18);
        Icon(parent,locked?Mark.Lock:Mark.Check,R(86,6,30,30));
    }

    private void Strip(int count,Action<int,Rect2> card)
    {
        int n=Math.Min(count-first,Capacity);
        float start=M-(n*132-12)/2;
        for(int i=0;i<n;++i) card(first+i,R(start+i*132,579,120,121));
        void Shift(int direction)
        {
            int next=first+direction*Capacity;
            if(page==Page.Menu) Browse(next);
            else { first=next; Render(); }
        }
        if(first>0) Key(ui,"Previous",R(start-90,599,74,78),()=>Shift(-1),Blue,Mark.Left);
        if(first+Capacity<count)
            Key(ui,"More",R(W-start+16,599,74,78),()=>Shift(1),Blue,Mark.Right);
    }

    private void Workshop()
    {
        Key(ui,"Home",R(20,7,72,72),Back,Blue,Mark.Home);
        var session = game!;
        Title(session.Complete ? (index==list.Length-1 ? "Вся коллекция собрана!" : "Молодец!") : Current.Name);
        Text(ui,$"{session.Installed.Count} / {Current.Parts.Length}",R(W-142,5,133,77),30,"ffffff","Progress");
        if (session.Complete)
        {
            bool last=index==list.Length-1;
            MainButton("Next",last?"В гараж":"Дальше",Green,last?Mark.Home:Mark.Next,
                ()=>{ if(last) Show(Page.Menu); else StartLevel(index+1); });
            var again=Key(ui,"Again",R(M-(last?104:220),595,208,82),()=>StartLevel(index),Gold);
            Icon(again,Mark.Again,R(9,13,56,56));
            Text(again,"Ещё раз",R(61,0,140,82),25,"ffffff");
            if (!last)
            {
                var menu=Key(ui,"Menu",R(M+12,595,208,82),Back,Blue);
                Icon(menu,Mark.Home,R(9,13,56,56));
                Text(menu,"В гараж",R(61,0,140,82),25,"ffffff");
            }
            for(int i=0;i<32;i++)
            {
                float x=(i%2==0?1:-1)*(290+i*17%(int)(M-313));
                var confetti=Plate(ui,R(M+x,133+(i*91)%309,13,24),
                    new[]{Gold,"fc6176",Green,"ffffff"}[i%4],4);
                confetti.Rotation=i*.7f;
            }
            return;
        }
        Plate(ui,R(22,126,113,113),"ffffff");
        Picture(ui,Current.Tile,R(27,131,103,103));
        Plate(ui,R(M-234,477,468,56),"ffffff");
        caption=Text(ui,session.Selected?.Name ?? "Выбери деталь",R(M-226,477,452,56),26,Ink,"Hint");
        Strip(Current.Parts.Length,(i,r)=>
        {
            var p=Current.Parts[i];
            var slot=Plate(ui,r,"ffffff",24,6,"Card"+i);
            bool done=session.Installed.Contains(p.Id);
            Picture(slot,p.Tile,R(7,6,106,108)).Modulate=done ? new Color(1,1,1,.43f) : Colors.White;
            if (done) Badge(slot,false);
            else cards[slot]=p;
        });
        target=Icon(ui,Mark.Target,R(0,0,90,90),"ffffff","Target");
        RefreshHint();
    }

    private void RefreshHint()
    {
        var choice=game!.Selected;
        foreach(var (slot,p) in cards)
            slot.AddThemeStyleboxOverride("panel",Style(choice==p?"fff3ae":"ffffff",24,6,choice==p?5:0));
        caption!.Text=choice?.Name ?? "Выбери деталь";
        stage.UpdateParts(game);
        target!.Visible=choice!=null;
        if (choice!=null) target.Position=stage.Locate(choice)-target.Size/2;
    }

    private void ShowRemaining()
    {
        if(Current.Parts.Skip(first).Take(Capacity).Any(p=>!game!.Installed.Contains(p.Id))) return;
        int i=Array.FindIndex(Current.Parts,p=>!game!.Installed.Contains(p.Id));
        if(i>=0) first=i/Capacity*Capacity;
    }

    private void Install()
    {
        if(!game!.Fit(profile)) return;
        profile.Save();
        sound.Ring(profile.Volume,true,game.Complete);
        if(game.Complete)
        {
            Show(Page.Finish);
            voice.Praise(index==list.Length-1 && list.All(v=>profile.Done.Contains(v.Id)));
        }
        else { ShowRemaining(); Render(); }
    }

    private void Information()
    {
        Key(ui,"Back",R(20,7,72,72),Back,Blue,Mark.Left);
        Title(page==Page.About?"Об авторе":"Настройки");
        if(page==Page.About)
        {
            Plate(ui,R(M-375,139,750,522),"fffef4",42,10);
            contacts.Draw(ui,M);
            return;
        }
        Plate(ui,R(M-375,121,750,570),"fffef4",42,10);
        static float RowY(int row) => 143+row*90;
        void Row(string id,string label,int row,int value,int step,int min,int max,Action<int> change)
        {
            float y=RowY(row);
            Text(ui,label,R(M-355,y,348,74),26);
            void Adjust(int d)
            {
                change(Math.Clamp(value+d*step,min,max));
                profile.Save();
                if (id=="Music") music.SetTheme(false,profile.MusicVolume);
                else if (id=="Voice")
                {
                    voice.SetLevel(profile.VoiceVolume);
                    voice.Say(Current.Name);
                }
                else sound.Ring(profile.Volume);
                Render();
            }
            Key(ui,id+"Down",R(M+15,y,74,74),()=>Adjust(-1),Blue,Mark.Minus);
            Text(ui,value+" %",R(M+95,y,151,74),27);
            Key(ui,id+"Up",R(M+255,y,74,74),()=>Adjust(1),Blue,Mark.Plus);
        }
        Row("Volume","Звуки игры",0,profile.Volume,10,0,100,v=>profile.Volume=v);
        Row("Music","Музыка",1,profile.MusicVolume,10,0,100,v=>profile.MusicVolume=v);
        Row("Voice","Озвучка",2,profile.VoiceVolume,10,0,100,v=>profile.VoiceVolume=v);
        Row("Speed","Скорость поворота",3,profile.Speed,25,50,150,v=>profile.Speed=v);
        Text(ui,"Качество графики",R(M-355,RowY(4),348,74),26);
        var quality=Key(ui,"Quality",R(M+15,RowY(4),314,74),()=>
        {
            profile.High=!profile.High;
            profile.Save(); stage.Quality(profile.High); Render();
        },Green);
        Text(quality,profile.High?"Высокое":"Экономное",R(0,0,314,74),26,"ffffff");
        Text(ui,"Счётчик FPS",R(M-355,RowY(5),348,74),26);
        var toggle=Key(ui,"ToggleFps",R(M+15,RowY(5),314,74),()=>
        {
            profile.ShowFps=!profile.ShowFps;
            profile.Save();
            Render();
        },profile.ShowFps ? Green : "526e8c");
        Text(toggle,profile.ShowFps?"Включён":"Выключен",R(0,0,314,74),26,"ffffff");
    }

    private void Back()
    {
        if (welcome != null) { welcome.Close(); return; }
        if(page==Page.About && contacts.Cancel()) return;
        if(page!=Page.Menu) Show(Page.Menu);
        else GetTree().Quit();
    }

    public override void _Notification(int what)
    {
        if (!IsNodeReady()) return;
        if (what==NotificationWMGoBackRequest) Back();
        if (what==NotificationApplicationPaused || what==NotificationApplicationFocusOut)
            music.Suspend(true);
        if (what==NotificationApplicationResumed || what==NotificationApplicationFocusIn)
            music.Suspend(false);
        if (what==NotificationApplicationPaused || what==NotificationApplicationFocusOut || what==NotificationWMWindowFocusOut)
        {
            voice.Cancel();
            CancelGesture();
        }
    }

    private void CancelGesture()
    {
        gesture=Gesture.None;
        moved=false;
        drag?.QueueFree();
        drag=null;
    }

    private void RefreshFps()
    {
        double value=Engine.GetFramesPerSecond();
        fps!.Text=value>0 ? $"{value:0} FPS" : "— FPS";
        fpsDelay=.5;
    }

    public override void _Process(double delta)
    {
        if (fps!=null && (fpsDelay-=delta)<=0) RefreshFps();
        if (page!=Page.Build || game?.Selected is not Part part || target==null) return;
        target.Position=stage.Locate(part)-target.Size/2;
        target.PivotOffset=target.Size/2;
        target.Scale=Vector2.One*(1+.075f*Mathf.Sin(Time.GetTicksMsec()*.005f));
    }

    public override void _Input(InputEvent e)
    {
        if (welcome != null)
        {
            if (e is InputEventMouseButton { Pressed:true } || e.IsActionPressed("ui_cancel"))
                welcome.Close();
            if (e is InputEventMouse or InputEventKey) GetViewport().SetInputAsHandled();
            return;
        }
        if(e.IsActionPressed("ui_cancel"))
        {
            GetViewport().SetInputAsHandled();
            Back();
            return;
        }
        if(page is not (Page.Build or Page.Menu or Page.Finish)) return;
        if(e is not InputEventMouse mouse) return;
        var pos=root.GetGlobalTransform().AffineInverse()*mouse.Position;
        if(mouse is InputEventMouseButton { ButtonIndex: MouseButton.Left } b)
        {
            if(b.Canceled) { CancelGesture(); return; }
            if(b.Pressed) Begin(pos);
            else if(gesture!=Gesture.None)
            {
                GetViewport().SetInputAsHandled();
                bool accept=(gesture==Gesture.Card || gesture==Gesture.Target && !moved) && OnTarget(pos);
                CancelGesture();
                if(accept) Install();
                return;
            }
        }
        if(gesture==Gesture.None) return;
        GetViewport().SetInputAsHandled();
        if(mouse is not InputEventMouseMotion motion) return;
        if(pos.DistanceTo(origin)>12) moved=true;
        if(!moved) return;
        if(gesture==Gesture.Card)
        {
            drag??=Picture(ui,game!.Selected!.Tile,R(0,0,92,92),"Drag");
            drag.Position=pos-new Vector2(46,102);
        }
        else stage.Spin(motion.Relative.X/root.Scale.X*profile.Speed/100);
    }

    private bool OnTarget(Vector2 pos) => game?.Selected is Part p &&
        (pos.DistanceTo(stage.Locate(p))<=Hit || stage.HitsPart(p,pos));

    private void Begin(Vector2 pos)
    {
        CancelGesture();
        origin=pos;
        foreach(var (slot,p) in cards)
        {
            if(!slot.GetRect().HasPoint(pos) || !game!.Select(p)) continue;
            gesture=Gesture.Card;
            stage.Focus(p.Angle);
            voice.Say(p.Name);
            sound.Ring(profile.Volume);
            RefreshHint();
            return;
        }
        if(OnTarget(pos)) gesture=Gesture.Target;
        else if(pos.Y>109 && pos.Y<462) gesture=Gesture.Turn;
    }
}
