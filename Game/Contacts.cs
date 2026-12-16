using Godot;
using static Widgets;

public sealed class Contacts
{
    private sealed record Link(string Id, string Label, string Uri);
    private static readonly Link[] Links = [
        new("Email","d@osin.pro","mailto:d@osin.pro"),
        new("GitHub","github.com/dmitry-osin","https://github.com/dmitry-osin"),
        new("Website","osin.app","https://osin.app")
    ];

    private readonly Func<string,Error> open;
    private readonly Action render;
    private Link? choice;
    private bool failed;

    public Contacts(Func<string,Error> open,Action render)
    {
        this.open=open;
        this.render=render;
    }

    public bool Cancel()
    {
        if (choice == null) return false;
        choice=null;
        failed=false;
        render();
        return true;
    }

    public void Draw(Control page,float center)
    {
        if (choice is Link selected)
        {
            Confirmation(page,center,selected);
            return;
        }

        Put(page,new TextureRect { Texture=GD.Load<Texture2D>("res://Art/splash.png"),
            ExpandMode=TextureRect.ExpandModeEnum.IgnoreSize },R(center-200,151,94,94),"Logo");
        Text(page,"Dmitry Osin",R(center-112,163,318,64),39);
        Text(page,"Я создал эту игру для своей дочки Миланы,\n"+
            "чтобы вместе собирать машинки, смеяться\n"+
            "и придумывать, куда мы поедем в этот раз.",
            R(center-350,233,700,110),24,Ink,"Dedication");
        for (int i=0;i<Links.Length;++i)
        {
            var link=Links[i];
            var key=Key(page,link.Id,R(center-246,359+92*i,492,72),()=>
            {
                choice=link;
                render();
            },"d9f1fb");
            Text(key,link.Label,R(14,0,418,72),26,"12598e");
            Icon(key,Mark.Right,R(426,13,46,46),"12598e");
        }
    }

    private void Confirmation(Control page,float center,Link link)
    {
        Text(page,"Для взрослых",R(center-320,194,640,62),36);
        string question=link.Id=="Email" ? "Открыть почтовое приложение?" : "Открыть сайт в браузере?";
        Text(page,failed ? "Не удалось открыть ссылку" : question,R(center-340,280,680,60),27);
        Text(page,link.Label,R(center-340,340,680,60),26,"12598e");
        var cancel=Key(page,"CancelLink",R(center-284,465,264,84),()=>Cancel());
        Text(cancel,"Отмена",R(0,0,264,84),26,"ffffff");
        var go=Key(page,"OpenLink",R(center+20,465,264,84),()=>
        {
            if (choice != link) return;
            if (open(link.Uri)==Error.Ok) Cancel();
            else { failed=true; render(); }
        },Green);
        Text(go,failed ? "Повторить" : "Открыть",R(0,0,264,84),26,"ffffff");
    }
}
