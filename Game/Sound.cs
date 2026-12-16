using Godot;

public partial class Sound : AudioStreamPlayer
{
    private readonly AudioStreamWav select = Chime(523);
    private readonly AudioStreamWav fit = Chime(659, 880);
    private readonly AudioStreamWav finish = Chime(523, 659, 784, 1047);

    public void Ring(int volume, bool installed = false, bool complete = false)
    {
        if (volume == 0) { Stop(); return; }
        VolumeDb = Mathf.LinearToDb(volume / 100f);
        Stream = complete ? finish : installed ? fit : select;
        Play();
    }

    private static AudioStreamWav Chime(params int[] notes)
    {
        const int rate = 22050;
        int step = rate / 8;
        var samples = new byte[2 * (notes.Length + 2) * step];
        for (int i = 0; i < samples.Length / 2; i++)
        {
            double sample = 0;
            for (int j = 0; j < notes.Length; j++)
            {
                double t = (i - j * step) / (double)rate;
                if (t < 0) continue;
                double x = Math.Tau * notes[j] * t;
                sample += (Math.Sin(x) + .21 * Math.Sin(2*x)) * Math.Min(t*160,1) * Math.Exp(-17*t);
            }
            short value = (short)(sample * 10500);
            samples[i*2] = (byte)value;
            samples[i*2+1] = (byte)(value >> 8);
        }
        return new AudioStreamWav { MixRate = rate, Format = AudioStreamWav.FormatEnum.Format16Bits, Data = samples };
    }
}
