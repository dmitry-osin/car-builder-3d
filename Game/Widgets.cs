using Godot;

public enum Mark { Play, Left, Right, Home, Info, Gear, Check, Lock, Target, Again, Plus, Minus, Next }

public partial class Glyph : Control
{
    public Mark Symbol;
    public string Ink = "ffffff";
    public override void _Draw()
    {
        float scale = Mathf.Min(Size.X,Size.Y)/64;
        DrawSetTransform(Size/2,0,new Vector2(scale,scale));
        Color c = new(Ink);
        void Dot(float x,float y,float r) => DrawCircle(new(x,y),r,c,true,-1,true);
        void Bar(float x,float y,float u,float v,float width=7)
        {
            DrawLine(new(x,y),new(u,v),c,width,true);
            Dot(x,y,width/2); Dot(u,v,width/2);
        }
        void Arc(float r,float begin=0,float end=Mathf.Tau,float width=6) =>
            DrawArc(Vector2.Zero,r,begin,end,48,c,width,true);
        switch (Symbol)
        {
            case Mark.Play:
                DrawColoredPolygon([new(-12,-19),new(21,0),new(-12,19)],c);
                Bar(-12,-19,21,0); Bar(-12,19,21,0); Bar(-12,-19,-12,19); break;
            case Mark.Info:
                Arc(23); Dot(0,-10,4); Bar(0,1,0,12); break;
            case Mark.Home:
                Bar(-23,-2,0,-22); Bar(0,-22,23,-2);
                Bar(-15,-4,-15,17,10); Bar(15,-4,15,17,10);
                Bar(-14,3,14,3,10); Bar(-5,-6,5,-6,12); break;
            case Mark.Gear:
                Arc(16,0,Mathf.Tau,11);
                for (int i=0;i<8;i++)
                {
                    var p=Vector2.Right.Rotated(Mathf.Pi*i/4)*21;
                    Dot(p.X,p.Y,6);
                }
                break;
            case Mark.Check:
                Bar(-18,1,-5,14,9); Bar(-5,14,20,-14,9); break;
            case Mark.Lock:
                DrawArc(new(0,-6),12,Mathf.Pi,Mathf.Tau,24,c,7,true);
                DrawRect(new Rect2(-19,-5,38,28),c); break;
            case Mark.Target:
                c = new Color("117597"); Dot(0,0,29);
                c = Colors.White; Dot(0,0,26);
                c = new Color("ffac13"); Dot(0,0,22);
                c = Colors.White; Bar(-10,0,10,0,5); Bar(0,-10,0,10,5); break;
            case Mark.Again:
                Arc(19,-2.8f,2.52f); Bar(-20,-19,-18,-3); Bar(-18,-3,-5,-9); break;
            case Mark.Minus: case Mark.Plus:
                Bar(-16,0,16,0); if(Symbol==Mark.Plus) Bar(0,-16,0,16); break;
            default:
                int d=Symbol==Mark.Left?-1:1;
                Bar(-7*d,-16,9*d,0,9); Bar(9*d,0,-7*d,16,9);
                if(Symbol==Mark.Next) Bar(-21,0,4,0);
                break;
        }
    }
}

public static class Widgets
{
    public const string Ink = "183e66", Green = "12ba86", Blue = "208ae4", Gold = "ffae18";
    public static Rect2 R(float x,float y,float w,float h) => new(x,y,w,h);

    public static T Put<T>(Control parent,T node,Rect2 r,string name) where T:Control
    {
        node.Name=name;
        node.Position=r.Position;
        node.Size=r.Size;
        node.MouseFilter=Control.MouseFilterEnum.Ignore;
        parent.AddChild(node);
        return node;
    }

    public static StyleBoxFlat Style(string hex,int radius,int depth=0,int edge=0)
    {
        var col=new Color(hex);
        var style=new StyleBoxFlat { BgColor=col, ShadowColor=col.Darkened(.26f),
            ShadowSize=depth>0?1:0, ShadowOffset=new Vector2(0,depth), BorderColor=new Color("ffb311") };
        style.SetCornerRadiusAll(radius);
        style.SetBorderWidthAll(edge);
        return style;
    }

    public static Panel Plate(Control parent,Rect2 rect,string color,int radius=26,int depth=0,string id="Plate")
    {
        var node=Put(parent,new Panel(),rect,id);
        node.AddThemeStyleboxOverride("panel",Style(color,radius,depth));
        return node;
    }

    public static Label Text(Control parent,string text,Rect2 rect,int size,string color=Ink,string id="Text")
    {
        var label=Put(parent,new Label { Text=text, HorizontalAlignment=HorizontalAlignment.Center,
            VerticalAlignment=VerticalAlignment.Center, ClipText=true },rect,id);
        label.AddThemeColorOverride("font_color",new Color(color));
        label.AddThemeFontSizeOverride("font_size",size);
        label.AddThemeConstantOverride("outline_size",Math.Max(1,size/17));
        label.AddThemeColorOverride("font_outline_color",new Color(color));
        return label;
    }

    public static Glyph Icon(Control parent,Mark mark,Rect2 rect,string color="ffffff",string id="Icon") =>
        Put(parent,new Glyph { Symbol=mark, Ink=color },rect,id);

    public static Button Key(Control parent,string id,Rect2 rect,Action action,string color=Blue,Mark? icon=null)
    {
        var b=Put(parent,new Button { FocusMode=Control.FocusModeEnum.None },rect,id);
        b.MouseFilter=Control.MouseFilterEnum.Stop;
        b.AddThemeStyleboxOverride("normal",Style(color,24,6));
        b.AddThemeStyleboxOverride("hover",Style(color,24,6));
        b.AddThemeStyleboxOverride("pressed",Style(new Color(color).Darkened(.1f).ToHtml(),24,2));
        if(icon!=null) Icon(b,icon.Value,R(9,9,rect.Size.X-18,rect.Size.Y-18));
        b.Pressed+=action;
        return b;
    }

    public static TextureRect Picture(Control parent,int tile,Rect2 rect,string id="Picture")
    {
        const int pageSize = 12*12;
        string path = tile < pageSize ? "res://Art/cards.png" : "res://Art/extra.png";
        tile %= pageSize;
        var tex = new AtlasTexture { Atlas=GD.Load<Texture2D>(path),
            Region=R(tile%12*160,tile/12*160,160,160), FilterClip=true };
        return Put(parent,new TextureRect { Texture=tex, ExpandMode=TextureRect.ExpandModeEnum.IgnoreSize,
            StretchMode=TextureRect.StretchModeEnum.KeepAspectCentered },rect,id);
    }
}
