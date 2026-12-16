using Godot;

public sealed partial class Voice : AudioStreamPlayer
{
    private static readonly string[] Cheers =
    [
        "Молодец!", "Отличная работа!", "Как здорово получилось!",
        "Всё готово! Так держать!", "Прекрасно!"
    ];
    private int nextCheer;
    private string? pending;
    private bool enabled;

    public override void _Ready()
    {
        Music.EnsureBus("Voice");
        Bus = "Voice";
        Finished += () =>
        {
            if (pending is string praise) Say(praise);
        };
    }

    public void SetLevel(int percent)
    {
        enabled = percent > 0;
        if (!enabled) Cancel();
        VolumeLinear = percent / 100f;
    }

    public void Cancel()
    {
        pending = null;
        Stop();
        Stream = null;
    }

    public void Say(string label, bool keepCurrent = false)
    {
        if (!enabled) return;
        string path = $"res://Audio/ru/{label}.wav";
        // A selected vehicle has already been named, even if the child waited before Play.
        if (keepCurrent && Stream?.ResourcePath == path) return;
        Cancel();
        if (!ResourceLoader.Exists(path)) return;
        Stream = GD.Load<AudioStreamWav>(path);
        Play();
    }

    public void Praise(bool collectionComplete)
    {
        if (!enabled) return;
        string line = collectionComplete ? "Ура! Вся коллекция собрана!" : Cheers[nextCheer];
        nextCheer = (nextCheer + 1) % Cheers.Length;
        // A drop can complete the model while the last part is still being named.
        if (Playing) pending = line;
        else Say(line);
    }
}
