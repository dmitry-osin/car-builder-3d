using Godot;

public sealed partial class Music : Node
{
    private AudioStreamPlayer menu = null!;
    private AudioStreamPlayer build = null!;
    private bool inRound;
    private bool suspended;
    private int level;

    public override void _Ready()
    {
        menu = Track("Menu","menu");
        build = Track("Build","build");
    }

    private AudioStreamPlayer Track(string name, string file)
    {
        var wav = GD.Load<AudioStreamWav>($"res://Audio/{file}.wav");
        wav.LoopMode = AudioStreamWav.LoopModeEnum.Forward;
        wav.LoopBegin = 0;
        wav.LoopEnd = Mathf.RoundToInt(wav.GetLength()*wav.MixRate);
        var player = new AudioStreamPlayer { Name=name, Stream=wav, Bus="Music", VolumeLinear=0 };
        AddChild(player);
        return player;
    }

    public static void EnsureBus(string name)
    {
        if (AudioServer.GetBusIndex(name) >= 0) return;
        AudioServer.AddBus();
        AudioServer.SetBusName(AudioServer.BusCount-1,name);
    }

    public void SetTheme(bool round, int volume)
    {
        inRound = round;
        level = volume;
        if (volume == 0)
        {
            menu.Stop();
            build.Stop();
            menu.VolumeLinear = build.VolumeLinear = 0;
        }
        else if (!suspended)
        {
            var next = inRound ? build : menu;
            if (!next.Playing) next.Play();
        }
        SetProcess(volume > 0 && !suspended);
    }

    public void Suspend(bool pause)
    {
        if (suspended == pause) return;
        suspended = pause;
        menu.StreamPaused = build.StreamPaused = pause;
        SetTheme(inRound,level);
    }

    public override void _Process(double delta)
    {
        float gain = level * .0045f;
        bool settled = Fade(menu,inRound ? 0 : gain,(float)delta);
        settled &= Fade(build,inRound ? gain : 0,(float)delta);
        if (settled) SetProcess(false);
    }

    private static bool Fade(AudioStreamPlayer player,float target,float delta)
    {
        float value = Mathf.MoveToward(player.VolumeLinear,target,delta*.48f);
        player.VolumeLinear = value;
        if (value == 0 && player.Playing) player.Stop();
        return Mathf.IsEqualApprox(value,target);
    }
}
