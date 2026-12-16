using Godot;

public sealed partial class Stage : SubViewportContainer
{
    private readonly SubViewport view = new() {
        TransparentBg = true, OwnWorld3D = true, RenderTargetUpdateMode = SubViewport.UpdateMode.Always
    };
    private readonly Camera3D camera = new() { Projection = Camera3D.ProjectionType.Orthogonal };
    private readonly Node3D pivot = new();
    private readonly Dictionary<string, MeshInstance3D> meshes = new();
    private readonly StandardMaterial3D paint = new() {
        VertexColorUseAsAlbedo = true, VertexColorIsSrgb = true, Roughness = .53f
    };
    private readonly StandardMaterial3D glow = new() {
        Transparency = BaseMaterial3D.TransparencyEnum.Alpha, NoDepthTest = true,
        ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, AlbedoColor = new Color(.05f,1,.76f,.45f)
    };
    private Node3D? model;
    private Tween? turn;
    private Aabb bounds;

    public void Setup()
    {
        Name = "Stage";
        MouseFilter = MouseFilterEnum.Ignore;
        Stretch = true;
        AddChild(view);
        view.AddChild(pivot);
        view.AddChild(camera);
        camera.Position = new Vector3(0, 3.4f, 13);
        camera.LookAt(Vector3.Zero);
        camera.Environment = new Godot.Environment {
            BackgroundMode = Godot.Environment.BGMode.Color,
            BackgroundColor = Colors.Transparent,
            AmbientLightSource = Godot.Environment.AmbientSource.Color,
            AmbientLightColor = new Color("e2f1ff"), AmbientLightEnergy = .58f
        };
        view.AddChild(new DirectionalLight3D { RotationDegrees = new Vector3(-48, -32, 0), LightEnergy = .91f });
        view.AddChild(new DirectionalLight3D { RotationDegrees = new Vector3(-24, 145, 0), LightEnergy = .64f });
    }

    public void Quality(bool high)
    {
        StretchShrink = high ? 1 : 2;
        view.Msaa3D = high ? Viewport.Msaa.Msaa4X : Viewport.Msaa.Disabled;
    }

    public void LoadVehicle(Vehicle v)
    {
        turn?.Kill();
        model?.QueueFree();
        meshes.Clear();
        model = GD.Load<PackedScene>($"res://Art/{v.Id}.glb").Instantiate<Node3D>();
        pivot.AddChild(model);
        foreach (Node n in model.GetChildren())
        {
            var mesh = (MeshInstance3D)n;
            var box = mesh.Transform * mesh.GetAabb();
            bounds = meshes.Count == 0 ? box : bounds.Merge(box);
            mesh.MaterialOverride = paint;
            meshes.Add(n.Name.ToString(), mesh);
        }
        model.Position = -bounds.GetCenter();
        pivot.Rotation = new Vector3(0, -.54f, 0);
        Frame();
    }

    public void Frame()
    {
        float diameter = new Vector2(bounds.Size.X, bounds.Size.Z).Length();
        camera.Size = Mathf.Max(bounds.Size.Y * .97f + diameter * .26f,
            diameter * Size.Y / Mathf.Max(1, Size.X)) * 1.04f;
    }

    public void UpdateParts(Assembly? game)
    {
        foreach (var (id, mesh) in meshes)
        {
            bool hint = game?.Selected?.Id == id;
            mesh.Visible = game == null || id == "Frame" || hint || game.Installed.Contains(id);
            mesh.MaterialOverride = hint ? glow : paint;
        }
    }

    public void Focus(int angle)
    {
        turn?.Kill();
        var end = Mathf.LerpAngle(pivot.Rotation.Y, -Mathf.DegToRad(angle), 1);
        turn = CreateTween().SetEase(Tween.EaseType.Out).SetTrans(Tween.TransitionType.Cubic);
        turn.TweenProperty(pivot, "rotation:y", end, .38);
    }

    public void Spin(float dx)
    {
        turn?.Kill();
        pivot.RotateY(dx * .009f);
    }

    public Vector2 Locate(Part part)
    {
        var world = meshes[part.Id].GlobalPosition;
        return Position + camera.UnprojectPosition(world) * Size / (Vector2)view.Size;
    }

    public bool HitsPart(Part part, Vector2 point)
    {
        if (!GetRect().HasPoint(point)) return false;
        var mesh = meshes[part.Id];
        var screen = (point-Position) * (Vector2)view.Size / Size;
        var local = mesh.GlobalTransform.AffineInverse();
        var origin = local * camera.ProjectRayOrigin(screen);
        var direction = local.Basis * camera.ProjectRayNormal(screen);
        // Include disjoint pieces of a set without accepting the gaps between them.
        if (!mesh.GetAabb().IntersectsSegment(origin, origin+direction*30)) return false;
        return mesh.Mesh.GenerateTriangleMesh().IntersectRay(origin,direction).Count>0;
    }
}
