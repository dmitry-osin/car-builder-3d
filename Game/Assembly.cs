using System.Text.Json;

public sealed record Part(string Id, string Name, int Angle, int Tile);
public sealed record Vehicle(string Id, string Name, Part[] Parts, int Tile)
{
    public static Vehicle[] Catalog()
    {
        var list = JsonSerializer.Deserialize<Vehicle[]>(Godot.FileAccess.GetFileAsString("res://Art/catalog.json"))!;
        if (list.Length == 0 || list.DistinctBy(v => v.Id).Count() != list.Length ||
            list.Any(v => v.Parts.Length == 0 || v.Parts.DistinctBy(p => p.Id).Count() != v.Parts.Length))
            throw new InvalidDataException("Invalid workshop catalog");
        return list;
    }
}

public sealed class Assembly
{
    public Vehicle Vehicle { get; }
    public Part? Selected { get; private set; }
    public HashSet<string> Installed { get; }
    public bool Complete => Installed.Count == Vehicle.Parts.Length;

    public Assembly(Vehicle vehicle, Profile profile)
    {
        Vehicle = vehicle;
        if (!profile.Work.TryGetValue(vehicle.Id, out var saved))
            profile.Work[vehicle.Id] = saved = [];
        Installed = saved;
    }

    public bool Select(Part part)
    {
        if (!Vehicle.Parts.Contains(part) || Installed.Contains(part.Id)) return false;
        Selected = part;
        return true;
    }

    public bool Fit(Profile profile)
    {
        if (Selected == null || !Installed.Add(Selected.Id)) return false;
        Selected = null;
        if (Complete)
        {
            profile.Done.Add(Vehicle.Id);
            profile.Work.Remove(Vehicle.Id);
        }
        return true;
    }
}
