using Godot;

// A toy garage built in canvas coordinates, behind the transparent 3D viewport.
public partial class Backdrop : Control
{
    private Rect2 safe;

    public void Fit(Rect2 viewport, Control content)
    {
        // Extend the painted walls behind cutouts. Keep the podium under the toy.
        var full = content.GetTransform().AffineInverse() * viewport;
        Position = full.Position;
        Size = full.Size;
        safe = new Rect2(-full.Position,content.Size);
        QueueRedraw();
    }

    private void Box(float x,float y,float w,float h,string color) =>
        DrawRect(new Rect2(x,y,w,h),new Color(color));
    private void Dot(float x,float y,float r,string color) =>
        DrawCircle(new Vector2(x,y),r,new Color(color),true,-1,true);
    private void Line(float x,float y,float a,float b,float w,string c) =>
        DrawLine(new Vector2(x,y),new Vector2(a,b),new Color(c),w,true);
    private void Oval(float x,float y,float w,float h,string c)
    {
        DrawSetTransform(new Vector2(x,y+safe.Position.Y),0,new Vector2(w/128,h/128));
        Dot(0,0,128,c);
        DrawSetTransform(new Vector2(0,safe.Position.Y));
    }

    private void Cloud(float x,float y)
    {
        Dot(x-52,y,25,"fffdf0");
        Dot(x-14,y-16,41,"fffdf0");
        Dot(x+28,y-7,31,"fffdf0");
        Dot(x+62,y+4,20,"fffdf0");
        Box(x-54,y,118,24,"fffdf0");
    }

    public override void _Draw()
    {
        float w=Size.X, m=safe.GetCenter().X, wall=Mathf.Max(82,safe.Size.X/2-445);
        float left=wall+safe.Position.X, right=safe.End.X-wall;
        Box(0,0,w,Size.Y,"224e77");
        DrawSetTransform(new Vector2(0,safe.Position.Y));
        for (int i=0; i<128; ++i)
            DrawRect(new Rect2(0,i*3.5f,w,4),new Color("50c9fa").Lerp(new Color("e6ffef"),i/127f));
        Dot(right-135,170,59,"fff4b1");
        Dot(right-135,170,48,"ffda56");
        Cloud(left+126,184);
        Cloud(right-130,233);
        Oval(m-244,398,445,113,"89dabc");
        Oval(m+312,411,398,121,"69ceb4");
        for (int i=0;i<14;i++)
        {
            float x=left+i*67, y=324+Mathf.Sin(i*2)*16;
            Dot(x,y,36,"41b494"); Dot(x,y-21,24,"41b494");
        }
        Box(0,333,w,67,"abdf60");
        for (float x=left; x<right; x+=58)
        {
            Box(x,318,20,69,"fff9dd");
            Dot(x+10,318,10,"fff9dd");
        }
        Box(0,343,w,14,"fff9dd");
        Box(0,378,w,Size.Y,"92d5dd");
        for (int i=-9;i<=9;i++)
            Line(m+i*80,378,m+i*255,720,3,"7cc4d1");
        foreach (int y in new[]{400,439,498,590}) Line(0,y,w,y,3,"7cc4d1");
        for (int j=0;j<2;j++)
        {
            float start=j==0?0:right, post=j==0?left-28:right;
            float width=j==0?left:w-right;
            Box(start,0,width,409,"3776a0");
            Box(start,115,width,251,"5495b4");
            for (float x=start+13; x<start+width; x+=23)
                for(int y=133;y<360;y+=23) Dot(x,y,3,"407fa5");
            if(wall>132)
            {
                float x=j==0?left-104:right+92;
                Line(x-22,176,x+13,264,16,"d9edf1");
                Dot(x-22,175,25,"d9edf1");
                Dot(x-28,163,14,"5495b4");
                Line(x,234,x+17,275,23,"ffab24");
                Box(start,312,width,16,"2b6388");
                for(int i=0;i<3;i++)
                {
                    Box(x-55+i*35,265,28,47,i==1?"f45e42":"ffe697");
                    Box(x-52+i*35,257,22,10,"244e78");
                }
            }
            Box(post,99,28,313,"245681");
            Box(post+5,99,17,313,"4089b3");
            for(int i=0;i<4;i++) Line(post+2,310+i*25,post+26,293+i*25,10,"ffcb42");
            Box(post-7,395,42,19,"244e78");
        }
        Box(0,0,w,98,"25527c");
        Box(0,-safe.Position.Y,w,88+safe.Position.Y,"316d99");
        Box(0,85,w,8,"559abb");
        Box(0,98,w,9,"ffce43");
        for (int i=-2;i<=2;i++)
        {
            float x=m+i*162;
            Line(x,2,x+64,84,8,"2a618e");
            Line(x+64,84,x+128,2,8,"2a618e");
        }
        float r=Mathf.Min(334,safe.Size.X*.33f);
        Oval(m,462,r+17,65,"5cabc1");
        Box(m-r,434,2*r,20,"265782");
        Oval(m,453,r,62,"265782");
        Oval(m,445,r,61,"ffae29");
        Oval(m,437,r,61,"fff8dd");
        Oval(m,437,r-17,53,"ccedef");
        Oval(m,429,r*.71f,29,"b5e3e7");
        Oval(m,425,r*.54f,19,"9ed6dd");
        Box(0,554,w,Size.Y,"224e77");
        Box(0,554,w,7,"fff5cd");
        Box(0,561,w,6,"5294ab");
    }
}
