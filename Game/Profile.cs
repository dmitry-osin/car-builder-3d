using System.Text.Json;
using System.Text.Json.Serialization;

public sealed class Profile
{
    public int Version { get; set; } = 1;
    public int Volume { get; set; } = 65;
    public int MusicVolume { get; set; } = 40;
    public int VoiceVolume { get; set; } = 80;
    public int Speed { get; set; } = 100;
    public bool High { get; set; } = true;
    public bool ShowFps { get; set; }
    public HashSet<string> Done { get; set; } = [];
    public Dictionary<string,HashSet<string>> Work { get; set; } = [];
    [JsonIgnore] public bool Warning { get; private set; }
    private bool readOnly;
    private bool recovered;
    private string path = "";

    public int Available(Vehicle[] list)
    {
        int first = Array.FindIndex(list, v => !Done.Contains(v.Id));
        return first < 0 ? list.Length - 1 : first;
    }

    public static Profile Load(string file, Vehicle[] list)
    {
        foreach (var source in new[] { file, file + ".bak" })
        {
            if (!File.Exists(source)) continue;
            try
            {
                string json = File.ReadAllText(source);
                using var doc = JsonDocument.Parse(json);
                if (doc.RootElement.GetProperty("Version").GetInt32() > 1)
                    return new Profile { readOnly = true, Warning = true };
                var data = JsonSerializer.Deserialize<Profile>(json);
                if (data is not { Version: 1, Work: not null, Done: not null }) continue;
                data.Volume = Math.Clamp(data.Volume, 0, 100);
                if (data.Volume == 0 && !doc.RootElement.TryGetProperty("MusicVolume",out _))
                    data.MusicVolume = 0;
                data.MusicVolume = Math.Clamp(data.MusicVolume, 0, 100);
                if (data.Volume == 0 && data.MusicVolume == 0 && !doc.RootElement.TryGetProperty("VoiceVolume",out _))
                    data.VoiceVolume = 0;
                data.VoiceVolume = Math.Clamp(data.VoiceVolume, 0, 100);
                data.Speed = Math.Clamp(data.Speed, 50, 150);
                foreach (var v in list)
                {
                    if (!data.Work.TryGetValue(v.Id, out var parts)) continue;
                    parts?.IntersectWith(v.Parts.Select(p => p.Id));
                    if (parts == null || parts.Count == v.Parts.Length) data.Work.Remove(v.Id);
                }
                data.path = file;
                data.Warning = data.recovered = source != file;
                return data;
            }
            catch (Exception e) when (e is IOException or JsonException or UnauthorizedAccessException
                or KeyNotFoundException or InvalidOperationException or FormatException) { }
        }
        return new Profile { path = file, Warning = File.Exists(file), recovered = File.Exists(file) };
    }

    public void Save()
    {
        if (readOnly) return;
        try
        {
            var json = JsonSerializer.Serialize(this);
            File.WriteAllText(path + ".tmp", json);
            if (File.ReadAllText(path + ".tmp") != json) throw new IOException();
            if (File.Exists(path) && !recovered) File.Copy(path, path + ".bak", true);
            File.Move(path + ".tmp", path, true);
            Warning = recovered = false;
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException) { Warning = true; }
    }
}
