using Godot;
using static Widgets;

public sealed partial class Welcome : Control
{
    private readonly Control logo = new();
    public Action? Finished { get; set; }
    private Tween? intro;

    public override void _Ready()
    {
        Name = "Welcome";
        MouseFilter = MouseFilterEnum.Stop;
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        Put(this,logo,R(0,0,800,540),"Logo");
        logo.PivotOffset = logo.Size/2;
        Put(logo,new TextureRect {
            Texture=GD.Load<Texture2D>("res://Art/splash.png"),
            ExpandMode=TextureRect.ExpandModeEnum.IgnoreSize
        },R(195,0,410,410),"Car");
        Text(logo,"Моя мастерская",R(0,402,800,110),76,"154789");
        var title=Text(logo,"Моя мастерская",R(0,394,800,110),76,"ffffff","Title");
        title.AddThemeConstantOverride("outline_size",9);
        title.AddThemeColorOverride("font_outline_color",new Color("17599e"));
        Resized += Fit;
        Fit();
        intro = CreateTween();
        intro.TweenInterval(1.05);
        intro.TweenProperty(this,"modulate:a",0,.25);
        intro.TweenCallback(Callable.From(Close));
    }

    private void Fit()
    {
        logo.Position=(Size-logo.Size)/2;
        logo.Scale=Vector2.One*Mathf.Min(Size.X/960,Size.Y/720);
        QueueRedraw();
    }

    public override void _Draw()
    {
        for (int i=0;i<100;i++)
            DrawRect(R(0,i*Size.Y/100,Size.X,Size.Y/100+1),
                new Color("09cef9").Lerp(new Color("1158cc"),i*.01f));
        Vector2 center=Size/2-Vector2.Down*Size.Y*.08f;
        for (int i=0;i<18;i++)
        {
            float angle=Mathf.Tau*i/18;
            Vector2 ray=Vector2.Right*Size.Length();
            DrawColoredPolygon([center, center+ray.Rotated(angle),center+ray.Rotated(angle+.135f)],
                new Color(1,1,1,.075f));
        }
    }

    public void Close()
    {
        intro?.Kill();
        Finished?.Invoke();
        Finished=null;
        QueueFree();
    }
}
