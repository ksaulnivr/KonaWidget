// KonaWidget: a small looping scene that sits on the Windows taskbar.
// Built with the C# compiler that ships with Windows (see build.ps1), so it needs nothing installed.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Globalization;
using System.IO.Compression;
using System.Net;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("KonaWidget")]
[assembly: AssemblyProduct("KonaWidget")]
[assembly: AssemblyVersion(Updates.Version)]
[assembly: DefaultDllImportSearchPaths(DllImportSearchPath.System32)]

static class Program
{
    static Mutex one; static bool only;

    [STAThread]
    static void Main(string[] args)
    {
        try { Native.SetDefaultDllDirectories(0x800); } catch (EntryPointNotFoundException) { } // before anything else: Windows' libraries from Windows' own folder, never from the folder he is in, such as Downloads
        Run(args);
    }
    [System.Runtime.CompilerServices.MethodImpl(System.Runtime.CompilerServices.MethodImplOptions.NoInlining)]
    static void Run(string[] args)
    {
        if (args.Length > 0 && args[0] == "remove") { Setup.Remove(args.Length > 1 && args[1] == "quietly"); return; } // from Windows' own list of apps
        if (args.Length == 0 && Native.Elevated()) // he would hand those rights to files that any program can change
        {
            MessageBox.Show("He doesn't need administrator rights, and it's safer without them. Open him the normal way, with a double-click.", "KonaWidget", MessageBoxButtons.OK, MessageBoxIcon.Information); return;
        }
        if (args.Length == 0 && Setup.LivesElsewhere()) return;
        one = new Mutex(true, "KonaWidget", out only);
        var from = Handover.Read(args); // started by the version he is taking over from, which is still on screen
        if (!only && from == null) return;
        try { Native.SetProcessDpiAwarenessContext(new IntPtr(-4)); } catch { }
        Application.EnableVisualStyles();
        Application.Run(new CatWindow(from));
        GC.KeepAlive(one);
    }

    // the old version has gone, or is about to: from here on this is the only one
    public static bool Claim() { if (!only && one != null) try { only = one.WaitOne(0); } catch (AbandonedMutexException) { only = true; } return only; }
}

// Which scene goes with which day. Holidays win over seasons; the ordinary days of a season take its spots in turn.
static class Dates
{
    public static Func<DateTime> Clock = () => DateTime.Now;

    // whoever's computer this is: month * 100 + day, or 0 until they have said
    public static int Birthday;
    static bool IsBirthday(DateTime day)
    {
        int md = day.Month * 100 + day.Day;
        return Birthday != 0 && (md == Birthday || (Birthday == 229 && md == 228 && !DateTime.IsLeapYear(day.Year)));
    }
    public static string BirthdayText { get { return new DateTime(2024, Birthday / 100, Birthday % 100).ToString("MMMM d", CultureInfo.InvariantCulture); } }

    public static string SceneFor(DateTime day)
    {
        int md = day.Month * 100 + day.Day;
        if (IsBirthday(day)) return "birthday"; // before anything else, whatever day it falls on
        if (md == 1122) return "adoption"; // the day he came home; some years it falls in Thanksgiving week, and wins
        if (md == 1231 || md == 101) return "newyear";
        if (md >= 210 && md <= 214) return "valentine";
        if (md >= 315 && md <= 317) return "stpatrick";
        var easter = Easter(day.Year);
        if (day.Date >= easter.AddDays(-7) && day.Date <= easter.AddDays(1)) return "easter";
        if (md >= 701 && md <= 704) return "july4";
        if (md >= 1018 && md <= 1031) return "halloween";
        var thanks = new DateTime(day.Year, 11, 1); // the fourth Thursday, from the Monday before to the day after
        thanks = thanks.AddDays((DayOfWeek.Thursday - thanks.DayOfWeek + 7) % 7 + 21);
        if (day.Date >= thanks.AddDays(-3) && day.Date <= thanks.AddDays(1)) return "thanksgiving";
        if (md >= 1220 && md <= 1225) return "christmas";
        return SpotFor(day);
    }

    public static string SpotFor(DateTime day)
    {
        string season = SeasonOf(day);
        var spots = Array.FindAll(Scene.All, s => s[3] == season);
        return spots[(day.Date - new DateTime(2000, 1, 1)).Days % spots.Length][0];
    }

    static string SeasonOf(DateTime day) { return day.Month <= 2 || day.Month == 12 ? "winter" : day.Month <= 5 ? "spring" : day.Month <= 8 ? "summer" : "autumn"; }

    // how far on in its season an everyday place is, 0 the first weeks; out of season it looks its best, in the middle
    public static int Stage(string key, DateTime day)
    {
        var s = Array.Find(Scene.All, x => x[0] == key); int n = int.Parse(s[5]);
        if (s[3] != SeasonOf(day)) return n / 2;
        var from = new DateTime(day.Month <= 2 ? day.Year - 1 : day.Year, day.Month <= 2 ? 12 : day.Month / 3 * 3, 1);
        return Math.Min(n - 1, (int)((day.Date - from).TotalDays * n / (from.AddMonths(3) - from).TotalDays));
    }

    // how far the moon is past the sun, in degrees: 0 new, 90 half and growing, 180 full, 270 half and shrinking
    public static double Moon(DateTime utc)
    {
        const double R = Math.PI / 180; double d = (utc - new DateTime(2000, 1, 1, 12, 0, 0, DateTimeKind.Utc)).TotalDays;
        double g = (357.529 + .98560028 * d) * R, sun = 280.459 + .98564736 * d, L = 218.316 + 13.17639648 * d, M = (134.963 + 13.06499295 * d) * R, F = (93.272 + 13.2293502 * d) * R, D = (L - sun) * R;
        double moon = L + 6.289 * Math.Sin(M) + 1.274 * Math.Sin(2 * D - M) + .658 * Math.Sin(2 * D) + .214 * Math.Sin(2 * M) - .186 * Math.Sin(g) - .114 * Math.Sin(2 * F);
        double e = (moon - sun - 1.915 * Math.Sin(g) - .020 * Math.Sin(2 * g)) % 360; return e < 0 ? e + 360 : e;
    }

    public static string MoonName(double e)
    {
        return e < 12 || e > 348 ? "new moon" : e < 80 ? "waxing crescent" : e < 100 ? "first quarter" : e < 168 ? "waxing gibbous" : e <= 192 ? "full moon" : e < 260 ? "waning gibbous" : e < 280 ? "last quarter" : "waning crescent";
    }

    // the nights with shooting stars to look out for, by the evening they begin on
    static readonly int[] Showers = { 103, 421, 422, 504, 505, 730, 811, 812, 813, 1020, 1021, 1117, 1213, 1214, 1221, 1222 };
    public static bool Shower(DateTime now) { var eve = now.AddHours(-12); return Array.IndexOf(Showers, eve.Month * 100 + eve.Day) >= 0; }

    // around midnight on New Year's Eve he stays up
    public static bool StayUp(DateTime now) { return now.Month == 12 && now.Day == 31 && now.TimeOfDay.TotalMinutes >= 23 * 60 + 45 || now.Month == 1 && now.Day == 1 && now.TimeOfDay < Party; }
    public static readonly TimeSpan Party = TimeSpan.FromMinutes(15);

    // where the sun is: its height in degrees, and how far it is from its highest point today (minus in the morning)
    public static void Sun(DateTime utc, double lat, double lon, out double height, out double turn)
    {
        const double R = Math.PI / 180;
        double d = (utc - new DateTime(2000, 1, 1, 12, 0, 0, DateTimeKind.Utc)).TotalDays;
        double g = (357.529 + .98560028 * d) * R, l = (280.459 + .98564736 * d + 1.915 * Math.Sin(g) + .020 * Math.Sin(2 * g)) * R, e = 23.439 * R;
        double dec = Math.Asin(Math.Sin(e) * Math.Sin(l)), ra = Math.Atan2(Math.Cos(e) * Math.Sin(l), Math.Cos(l));
        turn = Math.IEEERemainder((18.697374558 + 24.06570982441908 * d) * 15 + lon - ra / R, 360);
        height = Math.Asin(Math.Sin(lat * R) * Math.Sin(dec) + Math.Cos(lat * R) * Math.Cos(dec) * Math.Cos(turn * R)) / R;
    }

    public static string TimeOfDay(DateTime utc, double lat, double lon)
    {
        double height, turn; Sun(utc, lat, lon, out height, out turn);
        if (height < -6) return "night";
        if (height < 5) return turn < 0 ? "dawn" : "dusk";
        return turn < -30 ? "morning" : "noon"; // the sun moves 15 degrees an hour, so morning ends two hours before it is highest
    }

    public static DateTime Easter(int y) // the usual church calendar sum
    {
        int a = y % 19, b = y / 100, c = y % 100, h = (19 * a + b - b / 4 - (b - (b + 8) / 25 + 1) / 3 + 15) % 30;
        int l = (32 + 2 * (b % 4) + 2 * (c / 4) - h - c % 4) % 7, m = (a + 11 * h + 22 * l) / 451, n = h + l - 7 * m + 114;
        return new DateTime(y, n / 31, n % 31 + 1);
    }
}

// The weather outside, from Open-Meteo.com. Nothing is asked until a city has been set, and then it is told only that city's rough position (and, while searching, the name typed).
class Report
{
    public string Kind; public double TempC; public DateTime Utc;
    public double SnowCm, DryHours = 99; // how deep the snow lies, and how long since it last rained
    public bool Wet { get { return Kind == "rain" || Kind == "storm"; } }
}

class Place { public string Name; public double Lat, Lon; }

static class Outside
{
    // Everything he gets from the internet comes through here: over https, only from the places named (or their subdomains), no more than max bytes, and within the time given.
    public static byte[] Take(string url, int max, int seconds, params string[] places)
    {
        ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
        var at = new Uri(url); var time = Stopwatch.StartNew();
        for (int hops = 0; hops < 6; hops++)
        {
            if (!Safe(at, places)) throw new InvalidDataException("sent to the wrong place");
            var q = (HttpWebRequest)WebRequest.Create(at); q.Timeout = q.ReadWriteTimeout = 15000; q.UserAgent = "KonaWidget"; q.AllowAutoRedirect = false;
            try
            {
                using (var a = (HttpWebResponse)q.GetResponse())
                {
                    int code = (int)a.StatusCode;
                    if (code >= 300) { string to = a.Headers["Location"]; if (string.IsNullOrEmpty(to)) throw new InvalidDataException("sent nowhere"); at = new Uri(at, to); continue; }
                    using (var from = a.GetResponseStream()) using (var all = new MemoryStream())
                    {
                        var part = new byte[65536]; int k;
                        while ((k = from.Read(part, 0, part.Length)) > 0)
                        {
                            if (all.Length + k > max) throw new InvalidDataException("too much");
                            if (time.Elapsed.TotalSeconds > seconds) throw new WebException("too slow", WebExceptionStatus.Timeout);
                            all.Write(part, 0, k);
                        }
                        return all.ToArray();
                    }
                }
            }
            catch { q.Abort(); throw; }
        }
        throw new InvalidDataException("sent round in circles");
    }
    static bool Safe(Uri at, string[] places)
    {
        return at.Scheme == "https" && at.IsDefaultPort && at.UserInfo == "" && Array.Exists(places, p => string.Equals(at.Host, p, StringComparison.OrdinalIgnoreCase) || at.Host.EndsWith("." + p, StringComparison.OrdinalIgnoreCase));
    }
    static string Get(string url) { return Encoding.UTF8.GetString(Take(url, 1 << 20, 60, "open-meteo.com")); }
    static Dictionary<string, object> Json(string s) { return (Dictionary<string, object>)new JavaScriptSerializer().DeserializeObject(s); }
    static DateTime When(object o) { return DateTime.Parse((string)o, CultureInfo.InvariantCulture); }
    static double Num(object o) { double d = Convert.ToDouble(o, CultureInfo.InvariantCulture); if (!(Math.Abs(d) < 1e6)) throw new InvalidDataException("not a number to believe"); return d; }

    public static Report Now(double lat, double lon)
    {
        return Read(Get(string.Format(CultureInfo.InvariantCulture, "https://api.open-meteo.com/v1/forecast?latitude={0:0.0}&longitude={1:0.0}&current=temperature_2m,weather_code,wind_speed_10m,wind_gusts_10m&hourly=snow_depth,rain,showers&past_hours=6&forecast_hours=1", lat, lon)));
    }

    public static Report Read(string json)
    {
        var j = Json(json); var c = (Dictionary<string, object>)j["current"];
        var r = new Report { Kind = Kind((int)Num(c["weather_code"]), Num(c["wind_speed_10m"]), Num(c["wind_gusts_10m"])), TempC = Num(c["temperature_2m"]), Utc = DateTime.UtcNow };
        object h; if (!j.TryGetValue("hourly", out h)) return r;
        var hours = (Dictionary<string, object>)h; var time = (object[])hours["time"]; object[] snow = (object[])hours["snow_depth"], rain = (object[])hours["rain"], showers = (object[])hours["showers"];
        var now = When(c["time"]);
        for (int i = 0; i < time.Length; i++) // each hour's rain is what fell in the hour before it
        {
            var t = When(time[i]); if (t > now) break;
            if (snow[i] != null) r.SnowCm = Num(snow[i]) * 100;
            if (Num(rain[i] ?? 0) + Num(showers[i] ?? 0) >= .3) r.DryHours = (now - t).TotalHours;
        }
        return r;
    }

    public static string Kind(int code, double wind, double gusts) // the weather service's own numbers; wind in km/h
    {
        if (code >= 95) return "storm";
        if ((code >= 71 && code <= 77) || code == 85 || code == 86) return "snow";
        if (code >= 51) return "rain";
        if (code == 45 || code == 48) return "fog";
        if (wind >= 32 || gusts >= 55) return "wind";
        return code >= 2 ? "cloudy" : "clear";
    }

    const string States = "AL Alabama,AK Alaska,AZ Arizona,AR Arkansas,CA California,CO Colorado,CT Connecticut,DE Delaware,DC District of Columbia,FL Florida,GA Georgia,HI Hawaii,ID Idaho,IL Illinois,IN Indiana,IA Iowa,KS Kansas,KY Kentucky,LA Louisiana,ME Maine,MD Maryland,MA Massachusetts,MI Michigan,MN Minnesota,MS Mississippi,MO Missouri,MT Montana,NE Nebraska,NV Nevada,NH New Hampshire,NJ New Jersey,NM New Mexico,NY New York,NC North Carolina,ND North Dakota,OH Ohio,OK Oklahoma,OR Oregon,PA Pennsylvania,RI Rhode Island,SC South Carolina,SD South Dakota,TN Tennessee,TX Texas,UT Utah,VT Vermont,VA Virginia,WA Washington,WV West Virginia,WI Wisconsin,WY Wyoming";

    // a name fit for a menu and for settings.txt
    static string Plain(string s) { var b = new StringBuilder(); foreach (char c in s) if (b.Length < 100) b.Append(c == '|' || char.IsControl(c) ? ' ' : c); return b.ToString(); }

    // "Austin", "Austin, TX" or "Austin, Texas"
    public static List<Place> Find(string text)
    {
        var part = text.Split(new[] { ',' }, 2); string more = part.Length > 1 ? part[1].Trim() : "";
        foreach (var s in States.Split(',')) if (s.StartsWith(more.ToUpperInvariant() + " ", StringComparison.Ordinal) && more.Length == 2) more = s.Substring(3);
        var j = Json(Get("https://geocoding-api.open-meteo.com/v1/search?count=" + (more == "" ? 10 : 50) + "&language=en&format=json&name=" + Uri.EscapeDataString(part[0].Trim())));
        var all = new List<Place>(); object found;
        if (!j.TryGetValue("results", out found)) return all;
        foreach (Dictionary<string, object> r in (object[])found)
        {
            var name = new List<string>();
            foreach (var k in new[] { "name", "admin1", "country" }) { object v; if (r.TryGetValue(k, out v) && v != null && !name.Contains((string)v)) name.Add((string)v); }
            all.Add(new Place { Name = Plain(string.Join(", ", name.ToArray())), Lat = Math.Round(Num(r["latitude"]), 1), Lon = Math.Round(Num(r["longitude"]), 1) });
        }
        var fit = all.FindAll(p => p.Name.IndexOf(", " + more, StringComparison.OrdinalIgnoreCase) >= 0);
        if (more != "" && fit.Count > 0) all = fit;
        return all.Count > 10 ? all.GetRange(0, 10) : all;
    }
}

// The box for typing a city into.
class CityBox : Form
{
    readonly TextBox text = new TextBox { Dock = DockStyle.Fill };
    readonly Button find = new Button { Text = "Find", AutoSize = true }, ok = new Button { Text = "Use this city", AutoSize = true, Enabled = false, DialogResult = DialogResult.OK };
    readonly ListBox list = new ListBox { Dock = DockStyle.Fill, IntegralHeight = false };
    readonly Label note = new Label { AutoSize = true, Dock = DockStyle.Fill };
    List<Place> places = new List<Place>();
    const string About = "His weather comes from Open-Meteo.com. It gets the name you type here, then your city's rough position about every half hour. Like any website, it also sees your internet address.";
    public Place Chosen { get { return list.SelectedIndex < 0 ? null : places[list.SelectedIndex]; } }

    public CityBox(Icon icon)
    {
        Text = "Your city"; Icon = icon; Font = SystemFonts.MessageBoxFont; AutoScaleMode = AutoScaleMode.Dpi; AutoScaleDimensions = new SizeF(96, 96); ClientSize = new Size(420, 320); MinimumSize = Size;
        StartPosition = FormStartPosition.CenterScreen; TopMost = true; MaximizeBox = MinimizeBox = false; Padding = new Padding(12);
        var cancel = new Button { Text = "Cancel", AutoSize = true, DialogResult = DialogResult.Cancel }; CancelButton = cancel; AcceptButton = find;
        var grid = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, RowCount = 4 };
        grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100)); grid.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        grid.RowStyles.Add(new RowStyle(SizeType.AutoSize)); grid.RowStyles.Add(new RowStyle(SizeType.Percent, 100)); grid.RowStyles.Add(new RowStyle(SizeType.AutoSize)); grid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
        var row = new FlowLayoutPanel { AutoSize = true, FlowDirection = FlowDirection.RightToLeft, Dock = DockStyle.Fill }; row.Controls.Add(cancel); row.Controls.Add(ok);
        text.AccessibleName = "City"; list.AccessibleName = "Matching cities"; text.Margin = new Padding(3, 5, 3, 3);
        grid.Controls.Add(text, 0, 0); grid.Controls.Add(find, 1, 0); grid.Controls.Add(list, 0, 1); grid.SetColumnSpan(list, 2); grid.Controls.Add(note, 0, 2); grid.SetColumnSpan(note, 2); grid.Controls.Add(row, 0, 3); grid.SetColumnSpan(row, 2);
        Controls.Add(grid); note.Text = About;
        find.Click += delegate { Search(); };
        text.TextChanged += delegate { AcceptButton = find; };
        list.SelectedIndexChanged += delegate { ok.Enabled = list.SelectedIndex >= 0; if (ok.Enabled) AcceptButton = ok; };
        list.DoubleClick += delegate { if (list.SelectedIndex >= 0) DialogResult = DialogResult.OK; };
    }

    void Search()
    {
        string want = text.Text.Trim();
        if (want.Length < 2) return;
        find.Enabled = false; note.Text = "Looking...";
        ThreadPool.QueueUserWorkItem(delegate
        {
            List<Place> got = null;
            try { got = Outside.Find(want); } catch { }
            try { BeginInvoke((Action)delegate { Show(got); }); } catch (InvalidOperationException) { } // closed meanwhile
        });
    }

    void Show(List<Place> got)
    {
        find.Enabled = true; places = got ?? new List<Place>(); ok.Enabled = false;
        list.Items.Clear(); foreach (var p in places) list.Items.Add(p.Name);
        note.Text = got == null ? "Couldn't reach the weather service. Check your internet connection and try again." : places.Count == 0 ? "No city by that name. Check the spelling, or try a bigger one nearby." : About;
        if (places.Count > 0) { list.SelectedIndex = 0; list.Focus(); }
    }
}

// Asks whose birthday to celebrate: the first time he starts, and from the menu.
class BirthdayBox : Form
{
    readonly ComboBox month = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 150 }, day = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 70 };
    readonly Button ok = new Button { Text = "Save", AutoSize = true, Enabled = false, DialogResult = DialogResult.OK };
    readonly CheckBox folder = new CheckBox { AutoSize = true, Checked = true, Text = "Give him a folder of his own" }, startup = new CheckBox { AutoSize = true, Checked = true, Text = "Start him with Windows" };
    public bool OwnFolder { get { return folder.Parent != null && folder.Checked; } }
    public bool Startup { get { return startup.Checked; } }
    public int Chosen { get { return month.SelectedIndex < 0 || day.SelectedIndex < 0 ? 0 : (month.SelectedIndex + 1) * 100 + day.SelectedIndex + 1; } }

    // welcome: he is new here, so settle him in as well; homeless: he sits among other files, such as in Downloads
    public BirthdayBox(Icon icon, int now, bool welcome = false, bool homeless = false)
    {
        Text = "Your birthday"; Icon = icon; Font = SystemFonts.MessageBoxFont; AutoScaleMode = AutoScaleMode.Dpi; AutoScaleDimensions = new SizeF(96, 96); FormBorderStyle = FormBorderStyle.FixedDialog;
        StartPosition = FormStartPosition.CenterScreen; TopMost = true; MaximizeBox = MinimizeBox = false; Padding = new Padding(16); AutoSize = true; AutoSizeMode = AutoSizeMode.GrowAndShrink; AcceptButton = ok;
        month.AccessibleName = "Month"; day.AccessibleName = "Day";
        for (int m = 1; m <= 12; m++) month.Items.Add(CultureInfo.InvariantCulture.DateTimeFormat.GetMonthName(m));
        var pick = new FlowLayoutPanel { AutoSize = true, Margin = new Padding(0, 10, 0, 10) }; pick.Controls.Add(month); pick.Controls.Add(day);
        var all = new TableLayoutPanel { AutoSize = true, ColumnCount = 1, Dock = DockStyle.Fill };
        all.Controls.Add(new Label { AutoSize = true, Text = "When is your birthday?" }); all.Controls.Add(pick);
        all.Controls.Add(new Label { AutoSize = true, MaximumSize = new Size(320, 0), Text = "He'll throw you a party on the day. The date stays on this computer, and you can change it from his menu." });
        if (welcome)
        {
            Text = "Welcome to KonaWidget"; ok.Text = "All set"; startup.Margin = new Padding(3, 12, 3, 0); folder.Margin = new Padding(3, 18, 3, 0);
            if (homeless)
            {
                all.Controls.Add(folder);
                all.Controls.Add(new Label { AutoSize = true, MaximumSize = new Size(300, 0), Margin = new Padding(20, 2, 3, 0), ForeColor = SystemColors.GrayText, Text = "So he doesn't get lost when you tidy up. The file you opened moves there, and you'll find him in the Start menu." });
            }
            all.Controls.Add(startup);
            if (homeless && Setup.Exposed) folder.CheckedChanged += delegate { startup.Enabled = folder.Checked; startup.Checked = folder.Checked; }; // not from Downloads, where any website can leave a file by his name
        }
        ok.Anchor = AnchorStyles.Right; ok.Margin = new Padding(3, 14, 3, 0); all.Controls.Add(ok); Controls.Add(all);
        month.SelectedIndexChanged += delegate { Days(); };
        day.SelectedIndexChanged += delegate { ok.Enabled = Chosen != 0; };
        if (now != 0) month.SelectedIndex = now / 100 - 1; else Days();
        if (now != 0) day.SelectedIndex = now % 100 - 1;
    }

    void Days() // as many as the month has, keeping the one picked if it can
    {
        int was = day.SelectedIndex, n = month.SelectedIndex < 0 ? 31 : DateTime.DaysInMonth(2024, month.SelectedIndex + 1);
        day.Items.Clear(); for (int d = 1; d <= n; d++) day.Items.Add(d);
        day.SelectedIndex = was < n ? was : -1; ok.Enabled = Chosen != 0;
    }
}

// How he spends an ordinary day: up and about at dawn and dusk, napping at noon, curled up at night. Never the same pose twice running.
static class Habits
{
    public static readonly string[][] Poses = { new[] { "sit", "Sitting up" }, new[] { "lie", "Lying down" }, new[] { "loaf", "Loaf" }, new[] { "curl", "Curled up asleep" }, new[] { "box", "In a box" } };
    static double[] Likes(string time)
    {
        switch (time) // sit, lie, loaf, curl
        {
            case "dawn": return new[] { 3.0, 3, 2, 2 };
            case "morning": return new[] { 3.0, 3, 2, 1 };
            case "noon": return new[] { 1.0, 2, 3, 3 };
            case "dusk": return new[] { 4.0, 3, 2, 1 };
            default: return new[] { .5, 1, 3, 6 };
        }
    }
    public const double BoxChance = .04; // about once in a day of company

    // out in the cold he stays tucked in or curled up
    public static bool Suits(string pose, bool freezing) { return !freezing || pose == "loaf" || pose == "curl" || pose == "box"; }

    public static string Next(string now, string time, bool freezing, Random chance, out double minutes)
    {
        minutes = 8 + chance.NextDouble() * 14;
        if (now != "box" && chance.NextDouble() < BoxChance) return "box";
        var w = Likes(time); double all = 0;
        for (int i = 0; i < 4; i++) { if (Poses[i][0] == now || !Suits(Poses[i][0], freezing)) w[i] = 0; all += w[i]; }
        double p = chance.NextDouble() * all; int k = 0;
        while (k < 3 && (p -= w[k]) >= 0) k++;
        while (w[k] == 0) k = (k + 3) % 4;
        if (Poses[k][0] == "curl") minutes *= 1.6;
        return Poses[k][0];
    }
}

// What it is like outside, as far as his scenes are concerned.
class Mood
{
    public string Weather = "clear", Time = "noon"; public bool Cold;
    public int Snow, Puddles; public bool Rainbow; // what the weather left behind: snow 0 none to 4 deep, puddles 0 none to 3 plenty
    public double Moon = 180; public bool South, Shower; // see Dates; south of the equator the moon stands the other way round
}

// A value on its way to another one.
class Ramp
{
    double from, to, began, length;
    public Ramp(double value) { from = to = value; }
    public double Goal { get { return to; } }
    public double At(double now) { return now <= began ? from : now >= began + length ? to : from + (to - from) * (now - began) / length; }
    public void To(double value, double now, double wait, double seconds) { if (value == to) return; from = At(now); to = value; began = now + wait; length = seconds; }
}

// One kind of weather at one time of day, with the pictures and the light that go with it.
class Outlook
{
    public readonly string Time, Weather, Kind; // Kind: what fills the air in front of the room, or null
    public readonly bool Lit, Shelter, Wet; // are the lamps on, is his umbrella up, is it raining on the ground
    public readonly ClipFile Sky, Fall;
    public readonly int[] Out = new int[3], In = new int[3]; // pictures run blue, green, red
    public readonly int[] Bands = new int[4], Cloud = new int[2]; // the colours of the sky from the top down, and of its clouds: top, underside
    static readonly string[][] Colours = Array.ConvertAll(Encoding.UTF8.GetString(ClipFile.Read("bands.txt")).Split('\n'), l => l.Split('|'));

    public Outlook(string time, string weather, bool open, bool summer)
    {
        Time = time; Weather = weather; Sky = new ClipFile("sky-" + time + "-" + weather + ".set");
        Lit = time == "dawn" || time == "dusk" || time == "night" || weather == "storm";
        Kind = weather == "clear" || weather == "cloudy" ? (summer && time == "night" ? "fireflies" : null) : weather;
        if (Kind != null) Fall = new ClipFile("fall-" + Kind + ".set");
        Wet = open && (Kind == "rain" || Kind == "storm"); Shelter = Wet || (open && Kind == "snow");
        int[] hour = Light(time, false), hourIn = Light(time, true), air = Light(weather, false);
        for (int k = 0; k < 3; k++) { Out[2 - k] = hour[k] * air[k] / 256; In[2 - k] = hourIn[k] * (256 + air[k]) / 512; }
        var c = Array.Find(Colours, x => x[0] == time && x[1] == weather);
        for (int k = 0; k < 6; k++) (k < 4 ? Bands : Cloud)[k % 4] = int.Parse(c[k + 2], NumberStyles.HexNumber, CultureInfo.InvariantCulture);
    }

    public bool Night { get { return Time == "night"; } }
    public bool Fair { get { return Weather == "clear" || Weather == "wind" || Weather == "cloudy"; } }
    public bool Sun { get { return !Night && Fair && (Weather != "cloudy" || Time == "dawn" || Time == "dusk"); } }
    public bool Overcast { get { return Weather == "cloudy" || Weather == "rain" || Weather == "storm" || Weather == "snow"; } }
    public string Mist { get { return Weather == "fog" && Night ? "moon" : Time == "dawn" && Weather != "rain" && Weather != "storm" ? "dawn" : ""; } }
    public string Clouds { get { return Weather == "clear" ? Time == "morning" || Time == "night" ? Time : "day" : Weather == "rain" || Weather == "storm" || Weather == "snow" ? "heavy" : Weather; } } // which have the same clouds in the same places

    // how much light there is, in 256ths of red, green and blue
    static int[] Light(string key, bool inside)
    {
        switch (key)
        {
            case "dawn": return inside ? new[] { 226, 212, 220 } : new[] { 236, 212, 228 };
            case "morning": return inside ? new[] { 256, 248, 236 } : new[] { 258, 248, 226 };
            case "dusk": return inside ? new[] { 238, 218, 200 } : new[] { 262, 214, 196 };
            case "night": return inside ? new[] { 170, 152, 146 } : new[] { 112, 128, 188 };
            case "cloudy": return new[] { 240, 242, 246 };
            case "rain": return new[] { 212, 220, 232 };
            case "storm": return new[] { 172, 182, 206 };
            case "snow": return new[] { 246, 250, 256 };
            case "fog": return new[] { 236, 240, 242 };
            default: return new[] { 256, 256, 256 };
        }
    }
}

// A file of short picture sequences, 72x54 blocks each; the layout is described in pixel.py.
class ClipFile
{
    public const int W = 72, H = 54, Bytes = W * H * 4;
    public const double Fps = 8;
    public readonly byte[] Data;
    public readonly int[] Start, Count;

    public ClipFile(string name)
    {
        Data = Read(name);
        int n = BitConverter.ToInt32(Data, 0), at = 4 + n * 8;
        Start = new int[n]; Count = new int[n];
        for (int i = 0; i < n; i++) { Count[i] = BitConverter.ToInt32(Data, 4 + i * 8); Start[i] = at; at += BitConverter.ToInt32(Data, 8 + i * 8); }
    }

    public static byte[] Read(string name)
    {
        using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream(name))
        using (var m = new MemoryStream()) { s.CopyTo(m); return m.ToArray(); }
    }
}

// One sequence being played.
class Player
{
    static readonly byte[] delta = new byte[ClipFile.Bytes];
    readonly ClipFile file;
    readonly int start;
    int at;
    public readonly int Id, Count;
    public readonly byte[] Pixels = new byte[ClipFile.Bytes];
    public readonly double Began;
    public int Frame = -1;

    public readonly int Layer; // for reactions: 0 the room, 1 the sky, 2 what is falling, 3 the umbrella, 4 a shooting star

    public Player(ClipFile file, int id, double began, int layer = 0) { this.file = file; Id = id; Began = began; Layer = layer; start = file.Start[id]; Count = file.Count[id]; }

    public bool ShowAt(int frame) // true if that changed anything
    {
        if (frame == Frame) return false;
        while (Frame != frame) Next();
        return true;
    }

    void Next()
    {
        Frame = (Frame + 1) % Count;
        if (Frame == 0) at = start;
        int n = BitConverter.ToInt32(file.Data, at);
        var to = Frame == 0 ? Pixels : delta;
        using (var z = new DeflateStream(new MemoryStream(file.Data, at + 4, n), CompressionMode.Decompress))
        {
            int have = 0, got;
            while (have < to.Length && (got = z.Read(to, have, to.Length - have)) > 0) have += got;
        }
        at += 4 + n;
        if (Frame != 0) unchecked { for (int i = 0; i < Pixels.Length; i++) Pixels[i] += delta[i]; }
    }
}

// A room with him in it. The loop never stops; what a click sets off is laid over it. Time decides everything, so nothing drifts.
// Everyday rooms also get the sky behind them, the weather in front, and the light of the hour; holiday rooms are kept as drawn.
class Scene
{
    public readonly string Key, Title;
    public readonly int Stage; // of its season
    public Mood Mood { get; private set; }
    public bool Quiet = false; // nothing by itself: no lightning, no gusts
    readonly bool everyday, open, newyear, moonRight;
    readonly string roomName;
    ClipFile room, umbrella; // the room as it is now, by day or by lamplight
    byte[] shelter; // his umbrella and the dry place under it, if it is up
    readonly byte[] roomMap, map; // map: the room's click areas with his own on top
    Player roomLoop, skyLoop, fallLoop;
    Outlook look; // how it is outside, or was before the change that is going on
    readonly string wears;
    ClipFile him; Player himLoop, awakeLoop; byte[] eyes; // awakeLoop: for the poses he dozes in, while there is a mouse to watch
    readonly List<Player> things = new List<Player>(); // reactions around him, oldest first
    readonly Random chance = new Random();
    readonly int[] lightOut = new int[3], lightIn = new int[3];
    readonly List<int> windy = new List<int>();
    double nextStar; ClipFile meteors;
    double nextBolt, nextGust, nextOwn, thunderAt = double.MaxValue;
    Player doing;                                      // what he himself is doing, if anything
    const int Look = 7, Thunder = 8, Own = 9, Extra = 10, Moving = 100, Birds = 5, Sky = 40, Puddle = 41, Umbrella = 42;

    // key|title|what he wears|season|out or in|stages|moon, in menu order
    public static readonly string[][] All = Array.ConvertAll(Encoding.UTF8.GetString(ClipFile.Read("scenes.txt")).Split('\n'), l => l.Split('|'));
    public static bool Exists(string key) { return Array.Exists(All, s => s[0] == key); }
    public static bool Everyday(string key) { return Array.Exists(All, s => s[0] == key && s[3] != ""); }

    public Scene(string key, Mood mood, string pose = "lie")
    {
        var s = Array.Find(All, x => x[0] == key);
        Key = key; Title = s[1]; Mood = mood; everyday = s[3] != ""; open = s[4] == "out"; newyear = key == "newyear"; moonRight = s[6] == "1"; Stage = Dates.Stage(key, Dates.Clock());
        string name = everyday ? key + "~" + Stage : key; roomName = name; roomMap = ClipFile.Read(name + ".map"); map = new byte[roomMap.Length]; wears = s[2];
        summer = s[3] == "summer"; if (everyday) look = new Outlook(mood.Time, mood.Weather, open, summer);
        room = new ClipFile(name + (everyday && look.Lit ? "@lit.room" : ".room"));
        roomLoop = new Player(room, 0, 0); Lie(pose);
        if (newyear) partyLoop = new Player(new ClipFile("newyear@party.room"), 0, 0);
        if (!everyday) return;
        snow = new Ramp(SnowFor(mood)); wetness = new Ramp(WetFor(mood)); bow = new Ramp(BowFor(mood)); Arrive();
        for (int i = ClipFile.W * ClipFile.H; i < map.Length; i++) if ((map[i] & 2) != 0) windy.Add(11 + i - ClipFile.W * ClipFile.H);
    }

    // ---------------------------------------------------------------- the weather turns, and the day goes by, while he gets on with things.
    // look is where it is coming from and ahead where it is going; how far along it is, 0 to 1, decides everything else.
    readonly bool summer;
    Outlook ahead; double turnBegan, turnFor, turnLength, turned; // turnLength: the seconds it was meant to take; turnFor: what it takes now that it has to hurry
    Player[] oldSky, newSky, oldFall, newFall; Player openUmbrella; ClipFile otherRoom; Player otherLoop; bool swapped;
    Ramp snow, wetness, bow; double lying, bowing; // how deep the snow lies (0 to 4), and how much of the rainbow shows, right now
    Player puddles; ClipFile puddleFile;
    public bool Turning { get { return ahead != null; } }
    public double Turned { get { return ahead == null ? 1 : turned; } }

    static double SnowFor(Mood m) { return Math.Max(m.Snow, m.Weather == "snow" ? 1 : 0); }
    double WetFor(Mood m) { return !open ? 0 : m.Weather == "rain" || m.Weather == "storm" ? 3 : m.Snow > 1 ? 0 : m.Puddles; }
    static double BowFor(Mood m) { return m.Rainbow && m.Time != "night" ? 1 : 0; }

    // what it is like now, if that has changed. False: still busy with the change before, which hurries up; ask again in a moment.
    public bool Change(Mood mood, double now, bool quick)
    {
        if (!everyday) { Mood = mood; return true; }
        bool weather = mood.Weather != Mood.Weather, hour = mood.Time != Mood.Time; double wait = 0;
        if (weather || hour)
        {
            if (ahead != null) { double left = quick ? .8 : 8, q = turned; if ((1 - q) * turnFor > left) { turnFor = left / (1 - q); turnBegan = now - q * turnFor; } return false; }
            ahead = new Outlook(mood.Time, mood.Weather, open, summer); turnLength = turnFor = weather ? quick ? 10 : hour ? 40 : 24 : quick ? 5 : 240; turnBegan = now; turned = 0; wait = turnLength;
            foreach (var p in things) if (p.Layer == 1) turnBegan = Math.Max(turnBegan, p.Began + p.Count / ClipFile.Fps); // let the sun take its shades off first
            oldSky = Loops(look.Sky, 2, 3, 4); newSky = Loops(ahead.Sky, 2, 3, 4);
            oldFall = look.Kind == null || look.Kind == "fog" ? new Player[0] : Loops(look.Fall, 2, 3); newFall = ahead.Kind == null ? new Player[0] : ahead.Kind == "fog" ? Loops(ahead.Fall, 0) : Loops(ahead.Fall, 2, 3, 0);
            if (look.Shelter != ahead.Shelter) { umbrella = umbrella ?? new ClipFile("umbrella.set"); openUmbrella = new Player(umbrella, ahead.Shelter ? 2 : 3, 0); }
            if (look.Lit != ahead.Lit) { otherRoom = new ClipFile(roomName + (ahead.Lit ? "@lit.room" : ".room")); otherLoop = new Player(otherRoom, 0, 0); swapped = false; }
            if (weather) Steps();
            else { steps.Clear(); if (look.Kind != ahead.Kind) Steps(); }
        }
        Mood = mood;
        snow.To(SnowFor(mood), now, mood.Weather == "snow" ? wait * .6 : wait * .5, quick ? 15 : 60);
        wetness.To(WetFor(mood), now, wait * .5, wait > 0 && look != null && ahead.Wet ? wait * .45 : quick ? 15 : 60);
        bow.To(BowFor(mood), now, wait * .8, quick ? 4 : 15);
        if (weather || hour) Turn(now, (int)(now * ClipFile.Fps + 1e-6));
        return true;
    }
    static Player[] Loops(ClipFile file, params int[] clips) { return Array.ConvertAll(clips, k => new Player(file, k, 0)); }

    // it is there: everything as it is on an ordinary day like this one
    void Arrive()
    {
        if (ahead != null)
        {
            look = ahead; ahead = null; if (otherLoop != null) { if (!swapped) Swap(); otherLoop = null; otherRoom = null; }
            oldSky = newSky = oldFall = newFall = null; openUmbrella = null; steps.Clear();
        }
        skyLoop = new Player(look.Sky, 0, 0); fallLoop = look.Fall == null ? null : new Player(look.Fall, 0, 0);
        shelter = null; if (look.Shelter) { umbrella = umbrella ?? new ClipFile("umbrella.set"); var p = new Player(umbrella, 0, 0); p.ShowAt(0); shelter = p.Pixels; }
        for (int k = 0; k < 3; k++) { lightOut[k] = look.Out[k]; lightIn[k] = look.In[k]; }
    }

    // the lamps go on or off; whatever was going on in the room goes on
    void Swap()
    {
        var r = room; room = otherRoom; otherRoom = r; var l = roomLoop; roomLoop = otherLoop; otherLoop = l; swapped = !swapped;
        for (int i = 0; i < things.Count; i++) if (things[i].Layer == 0) things[i] = new Player(room, things[i].Id, things[i].Began);
    }

    double Part(double a, double b) { return Math.Max(0, Math.Min(1, (turned - a) / (b - a))); } // how much of what happens between a and b of the way has happened
    static double Ease(double q) { return q * q * (3 - 2 * q); }
    static double Mix(double a, double b, double q) { return a + (b - a) * q; }
    static int MixColour(int a, int b, double q) { int c = 0; for (int k = 0; k < 24; k += 8) c |= (int)Math.Round(Mix(a >> k & 255, b >> k & 255, q)) << k; return c; }
    bool Clearing { get { return look.Kind != null && look.Kind != "fireflies" && look.Kind != "wind" && !ahead.Overcast; } } // first it stops, then the clouds go
    double Tint { get { return look.Weather == ahead.Weather ? Part(0, .98) : Clearing ? Part(.3, .95) : Part(.05, .6); } }

    // rain and snow come in with a few drops, then more; the first have to fall all the way down before there are any at the bottom, and the last do too
    class Step { public double At; public Player Falls; public string Kind; public double Front; }
    readonly List<Step> steps = new List<Step>();
    void Steps()
    {
        steps.Clear(); bool late = look.Weather == ahead.Weather, rains = (look.Kind == "rain" || look.Kind == "storm") && (ahead.Kind == "rain" || ahead.Kind == "storm");
        if (rains) { steps.Add(new Step { At = .45, Falls = newFall[2], Kind = ahead.Kind }); return; }
        if (oldFall.Length > 0) { steps.Add(new Step { At = .02, Falls = oldFall[1], Kind = look.Kind }); steps.Add(new Step { At = .12, Falls = oldFall[0], Kind = look.Kind }); steps.Add(new Step { At = .2, Kind = look.Kind }); }
        if (ahead.Kind != null && ahead.Kind != "fog") for (int k = 0; k < 3; k++) steps.Add(new Step { At = late ? .7 + k * .1 : .4 + k * .16, Falls = newFall[k], Kind = ahead.Kind });
    }

    void Turn(double now, int f)
    {
        turned = Math.Max(0, (now - turnBegan) / turnFor);
        if (turned >= 1) { Arrive(); return; }
        foreach (var set in new[] { oldSky, newSky, oldFall, newFall }) foreach (var p in set) p.ShowAt(f % p.Count);
        for (int k = 0; k < 3; k++) { lightOut[k] = (int)Math.Round(Mix(look.Out[k], ahead.Out[k], Tint)); lightIn[k] = (int)Math.Round(Mix(look.In[k], ahead.In[k], Tint)); }
        for (int k = 0; k < steps.Count; k++)
        {
            var s = steps[k]; double fall = s.Kind == "snow" ? k < 3 && oldFall.Length > 0 ? 9 : 5 : s.Kind == "wind" ? 3 : 1.2;
            s.Front = (turned - s.At) * turnLength / Math.Min(fall, (.97 - s.At) * turnLength);
        }
        if (otherLoop != null)
        {
            otherLoop.ShowAt(f % otherLoop.Count);
            double t = (turned - (!ahead.Lit ? .75 : ahead.Night ? .45 : .6)) * turnLength; bool on = t >= 0 && (!ahead.Lit || t < .15 || t >= .35); // they flicker when they come on
            if (on != swapped) { Swap(); roomLoop.ShowAt(f % roomLoop.Count); }
        }
        if (openUmbrella != null)
        {
            double t = (turned - (ahead.Shelter ? .5 : .32)) * turnLength / Math.Min(1, .25 * turnLength); // up in one second
            if (t >= 0 && t < 1) { things.RemoveAll(p => p.Layer == 3); openUmbrella.ShowAt((int)(t * openUmbrella.Count)); shelter = openUmbrella.Pixels; }
            else if (t >= 1 && !ahead.Shelter) shelter = null;
            else if (t >= 1 && openUmbrella.Id == 2) { openUmbrella = new Player(umbrella, 0, 0); openUmbrella.ShowAt(0); shelter = openUmbrella.Pixels; }
            else if (t >= 1) shelter = openUmbrella.Pixels;
        }
    }

    // the sky on its way from one to the other
    void TurnSky()
    {
        double c = Tint; var band = new int[4]; for (int k = 0; k < 4; k++) band[k] = MixColour(look.Bands[k], ahead.Bands[k], c);
        for (int i = 0; i < air.Length; i += 4) { int y = i / 4 / ClipFile.W, b = band[y < 13 ? 0 : y < 21 ? 1 : y < 29 ? 2 : 3]; air[i] = (byte)b; air[i + 1] = (byte)(b >> 8); air[i + 2] = (byte)(b >> 16); air[i + 3] = Open; }
        double starsA = ahead.Night ? 1 - c : 1 - Part(0, .5), starsB = look.Night ? c : Part(.45, .97); // they come out one by one
        byte[] a = oldSky[0].Pixels, z = newSky[0].Pixels;
        for (int i = 0; i < air.Length; i += 4) { bool p = a[i + 3] != 0, q = z[i + 3] != 0; if (!p && !q) continue; double h = (uint)(i / 4 * 2654435761u) / 4294967296.0; if ((p && q) || (p ? h < starsA : h < starsB)) Buffer.BlockCopy(p ? a : z, i, air, i, 3); }
        bool moonA = look.Night && look.Fair, moonB = ahead.Night && ahead.Fair;
        if (look.Night && ahead.Night) DrawMoon(0, Mix(moonA ? 1 : 0, moonB ? 1 : 0, c)); else if (moonA) DrawMoon((int)Math.Round(36 * Part(0, .45)), 1); else if (moonB) DrawMoon((int)Math.Round(36 * (1 - Ease(Part(.5, .97)))), 1);
        TurnSun(c);
        if (look.Mist == ahead.Mist) { if (look.Mist != "") Haze(oldSky[1].Pixels, 1); } else { Haze(oldSky[1].Pixels, 1 - c); Haze(newSky[1].Pixels, c); }
        double go = Clearing ? Part(.3, .97) : look.Weather == ahead.Weather ? Part(0, .98) : Part(0, .55); int off = (int)Math.Round(92 * Ease(go));
        if (look.Clouds == ahead.Clouds) Clouds(newSky[2].Pixels, ahead, 0, c);
        else if (look.Overcast && ahead.Overcast) { bool more = look.Weather == "cloudy"; Clouds((more ? oldSky : newSky)[2].Pixels, more ? look : ahead, 0, c); Clouds((more ? newSky : oldSky)[2].Pixels, more ? ahead : look, more ? off - 92 : off, c); }
        else { Clouds(oldSky[2].Pixels, look, off, c); Clouds(newSky[2].Pixels, ahead, off - 92, c); }
    }

    void Haze(byte[] p, double s)
    {
        for (int i = 0; i < air.Length; i += 4) if (p[i + 3] != 0 && s > 0) for (int k = 0; k < 3; k++) air[i + k] = (byte)(s == 1 ? p[i + k] + air[i + k] * (255 - p[i + 3]) / 255 : p[i + k] * s + air[i + k] * (255 - p[i + 3] * s) / 255);
    }

    void Clouds(byte[] p, Outlook whose, int dx, double c)
    {
        int top = MixColour(look.Cloud[0], ahead.Cloud[0], c), under = MixColour(look.Cloud[1], ahead.Cloud[1], c);
        for (int y = 0; y < ClipFile.H; y++)
            for (int x = Math.Max(0, dx); x < Math.Min(ClipFile.W, ClipFile.W + dx); x++)
            {
                int j = (y * ClipFile.W + x - dx) * 4; if (p[j + 3] == 0) continue;
                Dot(x, y, (p[j] | p[j + 1] << 8 | p[j + 2] << 16) == whose.Cloud[0] ? top : under, 1);
            }
    }

    void Dot(int x, int y, int colour, double s)
    {
        if (x < 0 || y < 0 || x >= ClipFile.W || y >= ClipFile.H) return;
        int i = (y * ClipFile.W + x) * 4; for (int k = 0; k < 3; k++) air[i + k] = (byte)Math.Round(Mix(air[i + k], colour >> 8 * k & 255, s)); if (s > .5) air[i + 3] = 255;
    }

    // the sun: where it stands, how wide its glow and itself, their colours, and whether it has rays (the same as in sky.py)
    struct SunLook { public double X, Y, Glow, Size, Rays; public int GlowColour, Colour; }
    static SunLook SunAt(string time)
    {
        switch (time)
        {
            case "dawn": return new SunLook { X = 29, Y = 27, Glow = 7, Size = 5, GlowColour = 0xffd3bd, Colour = 0xfff3d0 };
            case "morning": return new SunLook { X = 29, Y = 14, Glow = 7.5, Size = 4.5, Rays = 1, GlowColour = 0xfbeec2, Colour = 0xffd23f };
            case "dusk": return new SunLook { X = 29, Y = 25, Glow = 8, Size = 6, GlowColour = 0xf7a873, Colour = 0xffe39a };
            default: return new SunLook { X = 46, Y = 11, Glow = 4.5, Size = 4.5, Rays = 1, GlowColour = 0xffd23f, Colour = 0xffd23f };
        }
    }

    void TurnSun(double c)
    {
        SunLook a, b; double q = 0, s;
        if (look.Night && ahead.Night) return;
        if (look.Night) { b = a = SunAt(ahead.Time); a.Y = 53; q = Ease(Part(.5, .97)); s = ahead.Sun ? 1 : 0; } // it comes up
        else if (ahead.Night) { a = b = SunAt(look.Time); b.Y = 53; q = Part(0, .5); s = look.Sun ? 1 : 0; } // and goes down
        else { a = SunAt(look.Time); b = SunAt(ahead.Time); q = Ease(Part(0, .98)); s = Mix(look.Sun ? 1 : 0, ahead.Sun ? 1 : 0, c); }
        if (s <= 0) return;
        double x = Math.Round(Mix(a.X, b.X, q)), y = Math.Round(Mix(a.Y, b.Y, q)), rays = Mix(a.Rays, b.Rays, q), size = Mix(a.Size, b.Size, q); int colour = MixColour(a.Colour, b.Colour, q), f = newSky[0].Frame;
        Disc(x, y, Mix(a.Glow, b.Glow, q), MixColour(a.GlowColour, b.GlowColour, q), s);
        for (int k = 0; k < 8 && rays > 0; k++)
        {
            double w = k * Math.PI / 4 + f / 80.0 * Math.PI / 2; int n = 7 + ((f / 4 + k) % 2 != 0 ? 1 : 0); n = 6 + (int)Math.Round((n - 6) * rays);
            for (int d = 6; d < n; d++) Dot((int)Math.Round(x - .5 + Math.Cos(w) * d), (int)Math.Round(y - .5 + Math.Sin(w) * d), 0xffe27a, s);
        }
        Disc(x, y, size, colour, s);
        if (rays > 0) for (int k = 0; k < 3; k++) Dot((int)x - 3 + k, (int)y - 3, MixColour(colour, 0xfff0a0, rays), s);
    }

    void Disc(double cx, double cy, double r, int colour, double s)
    {
        for (int y = (int)(cy - r) - 1; y < (int)(cy + r) + 2; y++)
        {
            double k = 1 - (y - cy) * (y - cy) / (r * r); if (k <= 0) continue;
            for (int x = (int)Math.Round(cx - r * Math.Sqrt(k)), x1 = (int)Math.Round(cx + r * Math.Sqrt(k)); x < x1; x++) Dot(x, y, colour, s);
        }
    }

    // what is falling at this block, a change of weather included
    void Falling(byte[] to, int i, int x, int y)
    {
        if (ahead == null) { if (fallLoop != null) Drop(fallLoop.Pixels, to, i, look.Kind == "fireflies", 1); return; }
        Player p = fallLoop; string kind = look.Kind;
        foreach (var s in steps) if ((s.Kind == "wind" ? x + 1 : y + 1) <= s.Front * (s.Kind == "wind" ? ClipFile.W : ClipFile.H)) { p = s.Falls; kind = s.Kind; }
        if (look.Kind == "fog" || ahead.Kind == "fog")
        {
            double a = look.Kind != ahead.Kind ? look.Kind == "fog" ? 1 - Part(0, .5) : Part(.25, .97) : 1;
            if (a > 0) Drop((look.Kind == "fog" ? fallLoop : newFall[0]).Pixels, to, i, false, a);
            if (p == fallLoop && look.Kind == "fog") p = null;
        }
        if (p != null) Drop(p.Pixels, to, i, kind == "fireflies", 1);
    }

    public bool Busy { get { return things.Count > 0 || doing != null || held != null || (newyear && preview >= 0); } }
    public bool Occupied { get { return doing != null || held != null; } }
    public bool Changed; // he has just finished moving over: time to blend into the new pose
    public string Pose { get; private set; }

    void Lie(string pose)
    {
        string name = "cat-" + wears + (pose == "lie" ? "" : "-" + pose);
        Pose = pose; him = new ClipFile(name + ".set"); himLoop = new Player(him, 0, 0); eyes = ClipFile.Read(name + ".eyes");
        awakeLoop = pose == "loaf" ? new Player(him, Extra, 0) : null;
        var his = ClipFile.Read(name + ".map");
        for (int i = 0; i < map.Length; i++) map[i] = i < his.Length && his[i] != 0 ? his[i] : roomMap[i];
    }

    // from one pose to the next, in the order of the clips in cat-*-moves.set; "up" is on his feet, where the big stretch begins and ends
    static readonly string[] Ways = { "sit lie", "lie sit", "lie loaf", "loaf lie", "loaf up", "up loaf", "up lie", "up sit", "up curl", "curl up", "sit box", "box sit" };
    readonly Queue<string> next = new Queue<string>(); // the moves still to come, after the one he is doing

    // the moves that take him there, one after another. The box comes when he is sitting up, and leaves him sitting.
    public static string[] Route(string from, string to)
    {
        if (from == to) return new string[0];
        if (to == "box") { var there = new List<string>(Route(from, "sit")); there.Add("sit box"); return there.ToArray(); }
        if (from == "box") { var back = new List<string> { "box sit" }; back.AddRange(Route("sit", to)); return back.ToArray(); }
        if (from == "curl") return to == "loaf" ? new[] { "curl up", "up loaf" } : new[] { "curl up", "stretch", "up " + to };
        if (from == "loaf" && to == "sit") return new[] { "loaf up", "stretch", "up sit" };
        string[] order = { "sit", "lie", "loaf", "up", "curl" }; int a = Array.IndexOf(order, from), b = Array.IndexOf(order, to); var way = new List<string>();
        for (; a < b; a++) way.Add(order[a] + " " + order[a + 1]);
        for (; a > b; a--) way.Add(order[a] + " " + order[a - 1]);
        return way.ToArray();
    }

    string way = ""; // the move he is making
    Player Move(double began) { way = next.Dequeue(); return Moves(began); }
    Player Moves(double began)
    {
        bool stretch = way == "stretch";
        return new Player(new ClipFile("cat-" + wears + (stretch ? "-stretch.set" : "-moves.set")), stretch ? 0 : Array.IndexOf(Ways, way), began, Moving);
    }

    // the room he was in is making way for this one: he goes on with whatever he was doing
    public void Continue(Scene from, double now)
    {
        nextOwn = from.nextOwn; next.Clear(); foreach (var w in from.next) next.Enqueue(w); way = from.way; var d = from.doing;
        doing = d == null ? null : d.Layer == Moving ? Moves(d.Began) : new Player(him, d.Id, d.Began, d.Layer);
        if (from.held != null) { held = new Player(him, him.Count.Length - 2, from.held.Began); held.ShowAt(from.held.Frame); }
        MoveTo(now);
    }

    // over to another pose, a good stretch after a nap
    public void Settle(string pose, double now)
    {
        next.Clear(); foreach (var way in Route(Pose, pose)) next.Enqueue(way);
        Lie(pose); nextOwn = 0;
        doing = next.Count > 0 ? Move(now) : null;
        MoveTo(now);
    }

    // being moved along the taskbar: he holds on, ears back, leaning as he is pulled (-2 to 2), and shakes himself once he is put down.
    // The last two clips of every pose are for this: see held and shake in cat.py.
    Player held;
    public bool Hold(bool on, int lean, double now)
    {
        bool was = held != null; int f = (int)(now * ClipFile.Fps + 1e-6);
        if (doing != null && doing.Layer == Moving) { held = null; return was; } // first things first
        if (on)
        {
            if (!was) { held = new Player(him, him.Count.Length - 2, now); doing = null; }
            int age = Age(held, f); return held.ShowAt(age == 0 ? 0 : 3 + lean + age / 4 % 2 * 5) | !was;
        }
        if (!was) return false;
        if (Age(held, f) > 1) { doing = new Player(him, him.Count.Length - 1, now); doing.ShowAt(0); }
        held = null; return true;
    }

    // his eyes on the mouse: where it is, in blocks. Only the pupils move, so his brow stays down where it belongs.
    bool watching; int gazeX, gazeY;
    public bool Watch(bool on, double x, double y, double now)
    {
        bool was = watching; int gx = gazeX, gy = gazeY; watching = on;
        if (on)
        {
            int f = (int)(now * ClipFile.Fps + 1e-6), at = f % 80 * 4 + (awakeLoop != null ? 320 : 0);
            if (eyes[at] != 255)
            {
                double dx = x - (eyes[at] + eyes[at + 2] + 3) / 2.0, dy = y - eyes[at + 1] - 1;
                gazeX = Math.Abs(dx) < 5 || Math.Abs(dx) < Math.Abs(dy) * .35 ? 0 : Math.Sign(dx); gazeY = dy > 5 && dy > Math.Abs(dx) * .3 ? 1 : 0;
            }
        }
        return was != watching || (watching && (gx != gazeX || gy != gazeY));
    }

    void Gaze(byte[] to)
    {
        var loop = awakeLoop ?? himLoop; int at = loop.Frame * 4 + (awakeLoop != null ? 320 : 0);
        if (doing != null || held != null || !watching || (gazeX == 0 && gazeY == 0) || eyes[at] == 255) return;
        for (int k = 0; k < 4; k += 2)
            for (int j = 0; j < 3; j++)
                for (int i = 0; i < 3; i++)
                {
                    int p = ((eyes[at + k + 1] + j) * ClipFile.W + eyes[at + k] + i) * 4; bool pupil = i == 1 + gazeX && (j == gazeY || j == gazeY + 1);
                    to[p] = pupil ? (byte)0x1a : (byte)0x78; to[p + 1] = pupil ? (byte)0x15 : (byte)0xdf; to[p + 2] = pupil ? (byte)0x14 : (byte)0xef; to[p + 3] = 255;
                }
    }

    // bring everything to this moment; true if the picture changed
    public bool MoveTo(double now)
    {
        int f = (int)(now * ClipFile.Fps + 1e-6);
        if (!Quiet) Stir(now);
        bool changed = roomLoop.ShowAt(f % roomLoop.Count) | himLoop.ShowAt(f % himLoop.Count);
        if (awakeLoop != null) changed |= awakeLoop.ShowAt(f % awakeLoop.Count);
        if (everyday)
        {
            if (ahead != null && changed) Turn(now, f); // eight times a second is enough
            changed |= skyLoop.ShowAt(f % skyLoop.Count); if (fallLoop != null) changed |= fallLoop.ShowAt(f % fallLoop.Count);
            lying = snow.At(now); bowing = bow.At(now); int dry = (int)Math.Round(6 - 2 * wetness.At(now)); // puddles dry up from the edges
            if (dry > 5) puddles = null; else if (puddles == null || puddles.Id != dry) puddles = new Player(puddleFile = puddleFile ?? new ClipFile("puddles.set"), dry, 0);
            if (puddles != null) changed |= puddles.ShowAt(f % puddles.Count);
        }
        if (newyear) changed |= Midnight(now, f);
        while (doing != null && next.Count > 0 && Age(doing, f) >= doing.Count) { doing = Move(doing.Began + doing.Count / ClipFile.Fps); changed = true; } // straight on into the next move
        if (doing != null) { if (Age(doing, f) >= doing.Count) { Changed |= doing.Layer == Moving; doing = null; changed = true; } else changed |= doing.ShowAt(Age(doing, f)); }
        changed |= things.RemoveAll(p => Age(p, f) >= p.Count) > 0;
        foreach (var p in things) changed |= p.ShowAt(Age(p, f));
        return changed;
    }
    static int Age(Player p, int f) { return Math.Max(0, f - (int)(p.Began * ClipFile.Fps + 1e-6)); }

    // lightning now and then in a storm, and he hears it; gusts when it blows
    void Stir(double now)
    {
        if (everyday && ahead == null && Mood.Weather == "storm")
        {
            if (nextBolt == 0) nextBolt = now + 4 + chance.NextDouble() * 10;
            if (now >= nextBolt) { nextBolt = now + 18 + chance.NextDouble() * 30; React(Sky, now); }
        }
        if (everyday && ahead == null && Mood.Time == "night" && (Mood.Weather == "clear" || Mood.Weather == "wind")) // a shooting star once in a while, and many on the right nights
        {
            if (nextStar == 0) nextStar = now + (Mood.Shower ? 3 : 60) + chance.NextDouble() * (Mood.Shower ? 6 : 500);
            if (now >= nextStar) { nextStar = now + (Mood.Shower ? 4 + chance.NextDouble() * 12 : 240 + chance.NextDouble() * 480); meteors = meteors ?? new ClipFile("meteors.set"); Start(meteors, chance.Next(Birds), 4, now); }
        }
        if (everyday && ahead == null && (Mood.Weather == "wind" || Mood.Weather == "storm") && windy.Count > 0)
        {
            if (nextGust == 0) nextGust = now + 2 + chance.NextDouble() * 4;
            if (now >= nextGust) { nextGust = now + 4 + chance.NextDouble() * 6; Start(room, windy[chance.Next(windy.Count)] - 10, 0, now); }
        }
        if (nextOwn == 0) nextOwn = now + 25 + chance.NextDouble() * 60; // a wash, a yawn, a wriggle
        if (now >= nextOwn) { nextOwn = now + 45 + chance.NextDouble() * 100; if (doing == null && held == null && !watching) doing = new Player(him, Own, now); }
        if (now >= thunderAt) { thunderAt = double.MaxValue; if (held != null) { } else if (doing == null || (doing.Id == Own && doing.Layer != Moving)) doing = new Player(him, Thunder, now); }
    }

    // which reaction belongs to this block (0 none, 1-8 his own, 11 and up things in the room, 40 and up the weather). Near misses count.
    public int At(int x, int y)
    {
        int here = map[y * ClipFile.W + x];
        if (puddles != null && y > 50) return Puddle;
        if (shelter != null && here > 8 && shelter[(y * ClipFile.W + x) * 4 + 3] != 0) return Umbrella;
        int best = 0, gap = int.MaxValue;
        for (int j = Math.Max(0, y - 2); j <= Math.Min(ClipFile.H - 1, y + 2); j++)
            for (int i = Math.Max(0, x - 2); i <= Math.Min(ClipFile.W - 1, x + 2); i++)
            {
                int a = map[j * ClipFile.W + i], g = (i - x) * (i - x) + (j - y) * (j - y);
                if (a != 0 && g < gap) { gap = g; best = a; }
            }
        return best == 0 && shelter != null && shelter[(y * ClipFile.W + x) * 4 + 3] != 0 ? Umbrella : best;
    }

    bool Start(ClipFile file, int clip, int layer, double now)
    {
        var old = things.Find(p => p.Id == clip && p.Layer == layer);
        if (old != null && old.Frame < old.Count * 2 / 5) return false; // already busy doing just that
        things.Remove(old);
        things.Add(new Player(file, clip, now, layer));
        return true;
    }

    public void React(int id, double now)
    {
        if (id == Sky)
        {
            if (ahead != null) { meteors = meteors ?? new ClipFile("meteors.set"); Start(meteors, Birds, 4, now); return; } // the sun and the clouds are busy; a few birds then
            if (!Start(look.Sky, 1, 1, now)) return;
            if (look.Fall != null) Start(look.Fall, 1, 2, now);
            if (Mood.Weather == "storm") thunderAt = now + .5;
            return;
        }
        if (id == Puddle) { Start(puddleFile, 6, 2, now); return; }
        if (id == Umbrella) { if (openUmbrella == null || openUmbrella.Id == 0) Start(umbrella, 1, 3, now); return; }
        if (id > 10)
        {
            if (!Start(room, id - 10, 0, now)) return;
            if (newyear && id == Tower && !Party(now)) preview = now;
            if ((map[ClipFile.W * ClipFile.H + id - 11] & 1) == 0) return;
            id = Look;
        }
        if (id < 1 || (doing != null && doing.Layer == Moving) || (doing != null && doing.Id == id && doing.Frame < doing.Count * 2 / 5)) return;
        doing = new Player(him, id, now);
    }

    readonly byte[] air = new byte[ClipFile.Bytes];
    static bool Keep(byte[] p, int i) { return p[i + 3] == 0 && p[i] == 1; } // clear with blue 1 = leave the loop showing
    static bool IsSky(byte[] p, int i) { return p[i + 3] == 0 && p[i] == 2; }
    static bool Dry(byte[] p, int i) { return p[i + 3] == 0 && p[i] == 3; }

    public void DrawTo(byte[] to)
    {
        Buffer.BlockCopy(newyear && partying ? partyLoop.Pixels : roomLoop.Pixels, 0, to, 0, to.Length);
        foreach (var p in things) if (p.Layer == 0) Lay(p.Pixels, to);
        if (everyday) Weather(to);
        if (newyear) Tell(to);
        var cat = (held ?? doing ?? (watching && awakeLoop != null ? awakeLoop : himLoop)).Pixels;
        for (int i = 0; i < to.Length; i += 4) if (cat[i + 3] != 0) Buffer.BlockCopy(cat, i, to, i, 4);
        Gaze(to);
    }

    static void Lay(byte[] p, byte[] to) { for (int i = 0; i < to.Length; i += 4) if (!Keep(p, i)) Buffer.BlockCopy(p, i, to, i, 4); }

    // what each block's alpha means: 255 indoors, 254 lit, 253 outdoors, 252 and 251 half lit outdoors and in; 250 outdoors and alive; 249, 248 and 247 bare ground outdoors, half lit, lit (see rooms.py)
    void Weather(byte[] to)
    {
        if (ahead != null) TurnSky(); else Buffer.BlockCopy(skyLoop.Pixels, 0, air, 0, air.Length);
        if (ahead == null || turned == 0) foreach (var p in things) if (p.Layer == 1) Lay(p.Pixels, air);
        foreach (var p in things) if (p.Layer == 4) for (int i = 0; i < air.Length; i += 4) if (air[i + 3] == Open && p.Pixels[i + 3] != 0) Buffer.BlockCopy(p.Pixels, i, air, i, 3);
        if (ahead == null && look.Night && look.Fair) DrawMoon(0, 1);
        if (bowing > 0) DrawRainbow();
        bool above = true; int cap = 0, level = (int)lying; double more = lying - level, cover = level > 3 ? Cover[4] : Mix(Cover[level], Cover[level + 1], more);
        var umb = shelter;
        foreach (var p in things) if (p.Layer == 3) umb = p.Pixels;
        for (int x = 0; x < ClipFile.W; x++)
        {
            above = open; int free = 0;                   // is this block open to the sky, and how many above it are?
            for (int y = 0; y < ClipFile.H; y++)
            {
                int i = (y * ClipFile.W + x) * 4, a = to[i + 3]; bool isSky = IsSky(to, i), ground = a >= 247 && a <= 249, outdoors = a == 253 || a == 252 || a == 250 || ground;
                if (puddles != null && puddles.Pixels[i + 3] != 0 && outdoors) { Buffer.BlockCopy(puddles.Pixels, i, to, i, 3); ground = false; }
                if (lying > 0 && ground && Patch[y * ClipFile.W + x] < cover) // it lies on the ground, in patches at first; near and far still show through it
                {
                    int l = (to[i] * 29 + to[i + 1] * 150 + to[i + 2] * 77) / 256 / 7;
                    to[i] = 255; to[i + 1] = (byte)Math.Min(252, 224 + l); to[i + 2] = (byte)Math.Min(248, 212 + l);
                }
                else if (lying > 0 && above && (a == 253 || a == 252) && y < 44 && (shelter == null || !Dry(shelter, i))) // and settles on everything else: into the top of big things, on top of thin ones
                {
                    int s = level + (more > .02 + .96 * Patch[(x * 29 % ClipFile.H) * ClipFile.W + x] ? 1 : 0), deep = s > 1 ? s - 1 : s == 1 && Patch[20 * ClipFile.W + x] < .6 ? 1 : 0, thick = 1; // on some a little sooner than on others
                    while (thick < 9 && y + thick < ClipFile.H && (to[i + thick * ClipFile.W * 4 + 3] == 253 || to[i + thick * ClipFile.W * 4 + 3] == 252)) thick++;
                    cap = Math.Min(deep, thick / 3);
                    for (int n = 1; n <= Math.Min(free, cap > 0 ? deep - cap : Math.Min(deep, 1)); n++)
                    {
                        int up = i - n * ClipFile.W * 4; if (umb != null && umb[up + 3] != 0) break;
                        to[up] = (byte)Math.Min(255, 255 * lightOut[0] / 256); to[up + 1] = (byte)Math.Min(255, 248 * lightOut[1] / 256); to[up + 2] = (byte)Math.Min(255, 244 * lightOut[2] / 256);
                    }
                }
                if (cap-- > 0) { to[i] = 255; to[i + 1] = 248; to[i + 2] = 244; }
                above = isSky || (open && a == 0) || ground; free = isSky || ground ? free + 1 : 0;
                if (isSky) { Buffer.BlockCopy(air, i, to, i, 3); to[i + 3] = 255; outdoors = true; }
                else if (a >= 247)
                {
                    if (a != 254 && a != 247)
                        for (int k = 0; k < 3; k++) { int l = outdoors ? lightOut[k] : lightIn[k]; if (a != 253 && a != 250 && a != 249 && a != 255) l = (l + 256) / 2; to[i + k] = (byte)Math.Min(255, to[i + k] * l / 256); }
                    to[i + 3] = 255;
                }
                if ((outdoors || (open && a == 254)) && (shelter == null || !Dry(shelter, i)))
                {
                    Falling(to, i, x, y);
                    foreach (var p in things) if (p.Layer == 2) Drop(p.Pixels, to, i, look.Kind == "fireflies", 1);
                }
                if (umb != null && umb[i + 3] != 0) Buffer.BlockCopy(umb, i, to, i, 4);
            }
        }
    }

    const int Open = 249; // in the sky pictures: nothing but sky here
    static readonly double[] Cover = { 0, .42, .8, 1.1, 1.1 };
    static readonly double[] Patch = Patches(); // which bits of ground go white first and thaw last: flat drifts, a few blocks across
    static double[] Patches()
    {
        var r = new Random(11); var rough = new double[22, 40];
        for (int j = 0; j < 22; j++) for (int i = 0; i < 40; i++) rough[j, i] = r.NextDouble();
        var p = new double[ClipFile.W * ClipFile.H]; var order = new int[p.Length]; var value = new double[p.Length];
        for (int y = 0; y < ClipFile.H; y++)
            for (int x = 0; x < ClipFile.W; x++)
            {
                double u = x / 6.0 + (y % 2) * .3, w = y / 2.6; int i = (int)u, j = (int)w; u -= i; w -= j;
                value[y * ClipFile.W + x] = (rough[j, i] * (1 - u) + rough[j, i + 1] * u) * (1 - w) + (rough[j + 1, i] * (1 - u) + rough[j + 1, i + 1] * u) * w; order[y * ClipFile.W + x] = y * ClipFile.W + x;
            }
        Array.Sort(value, order); for (int k = 0; k < order.Length; k++) p[order[k]] = k / (double)order.Length; // so that a cover of .4 is four blocks in ten
        return p;
    }

    // tonight's moon, as much of it as is lit; it stands wherever the room leaves the sky clear, and clouds pass in front
    void DrawMoon(int low, double s) // low: how far it still has to come up; s: how much of it the haze lets through
    {
        int cx = moonRight ? 46 : 28, cy = (moonRight ? 11 : 12) + low; double e = Mood.Moon * Math.PI / 180;
        if (Mood.Moon < 8 || Mood.Moon > 352 || s <= 0) return;
        for (int y = -5; y <= 5; y++)
            for (int x = -5; x <= 5; x++)
            {
                int i = ((cy + y) * ClipFile.W + cx + x) * 4; double w = Math.Sqrt(Math.Max(0, 27.5 - y * y)), q = Mood.South ? -x : x;
                if (x * x + y * y > 27.5 || cy + y >= ClipFile.H || air[i + 3] != Open) continue;
                bool on = Mood.Moon <= 180 ? q > w * Math.Cos(e) : q < -w * Math.Cos(e), dim = (x == -2 && y == -2) || (x == -1 && y == -2) || (x == 2 && y == 1) || (x == 2 && y == 2) || (x == -2 && y == 2) || (x == 1 && y == -4) || (x == 0 && y == 3);
                for (int k = 0; k < 3; k++) air[i + k] = (byte)Mix(air[i + k], on ? (dim ? 0xe2d6a8 : 0xf7eec6) >> 8 * k & 255 : (byte)(air[i + k] * .84 + 11), s);
            }
    }

    static readonly int[] Bow = { 0xe8504a, 0xf59a3c, 0xffdf5a, 0x5cc46a, 0x4a9ae8, 0x9a6ad0 };
    void DrawRainbow()
    {
        for (int y = 0; y < ClipFile.H; y++)
            for (int x = 0; x < ClipFile.W; x++)
            {
                int i = (y * ClipFile.W + x) * 4; double band = (33 - Math.Sqrt((x - 34.0) * (x - 34) + (y - 40.0) * (y - 40))) / 1.35;
                if (band < 0 || band >= 6 || air[i + 3] != Open) continue;
                for (int k = 0; k < 3; k++) air[i + k] = (byte)Mix(air[i + k], (air[i + k] * 11 + ((Bow[(int)band] >> 8 * k) & 255) * 9) / 20, bowing);
            }
    }

    // ---------------------------------------------------------------- New Year's Eve: the tower tells the real time, counts down the last minute, and at midnight the sky goes off.
    // A click on the tower shows it on any day.
    const int Tower = 13, FaceX = 12, FaceY = 12;
    readonly Player partyLoop; bool partying; double preview = -1; string told = "";
    int count = -1, minutes; // seconds still to go, or -1; where the hands are

    bool Party(double now) { var t = Dates.Clock(); return t.Month == 1 && t.Day == 1 && t.TimeOfDay < Dates.Party; }
    bool Midnight(double now, int f)
    {
        var t = Dates.Clock(); bool was = partying; double since = preview < 0 ? -1 : now - preview, left = (t.Date.AddDays(1) - t).TotalSeconds;
        minutes = t.Hour % 12 * 60 + t.Minute; count = t.Month == 12 && t.Day == 31 && left <= 60 ? (int)Math.Ceiling(left) : -1;
        partying = Party(now);
        if (preview >= 0 && (partying || count >= 0 || since > 14)) preview = -1;
        if (preview >= 0)
        {
            if (since < 1) minutes += (int)((720 - minutes) * since); else minutes = 720;
            if (since >= 1 && since < 4) count = 4 - (int)since; else partying = since >= 4;
        }
        if (partying && !was && !Quiet && (doing == null || doing.Layer != Moving)) doing = new Player(him, Thunder, now); // what was that?
        string tell = minutes + " " + count + " " + partying; bool changed = tell != told; told = tell;
        return changed | partyLoop.ShowAt(f % partyLoop.Count);
    }

    static readonly string[] Digits = { "01110100011000110001100011000101110", "00100011000010000100001000010001110", "01110100010000100010001000100011111", "11110000010000101110000010000111110", "00010001100101010010111110001000010",
        "11111100001111000001000011000101110", "00110010001000011110100011000101110", "11111000010001000100010000100001000", "01110100011000101110100011000101110", "01110100011000101111000010001001100" };
    static void Block(byte[] to, int x, int y, int colour) { if (x < 0 || y < 0 || x >= ClipFile.W || y >= ClipFile.H) return; int i = (y * ClipFile.W + x) * 4; to[i] = (byte)colour; to[i + 1] = (byte)(colour >> 8); to[i + 2] = (byte)(colour >> 16); to[i + 3] = 255; }
    static void Number(byte[] to, string text, int x, int y, int colour, int z)
    {
        for (int pass = 0; pass < 2; pass++) // a dark edge first, so it reads against the fireworks
            for (int n = 0; n < text.Length; n++)
                for (int k = 0; k < 35; k++)
                {
                    if (Digits[text[n] - '0'][k] == '0') continue;
                    int px = x + n * 6 * z + k % 5 * z, py = y + k / 5 * z;
                    if (pass == 0) { for (int j = -1; j <= z; j++) for (int i = -1; i <= z; i++) Block(to, px + i, py + j, 0x10142e); }
                    else for (int j = 0; j < z; j++) for (int i = 0; i < z; i++) Block(to, px + i, py + j, colour);
                }
    }

    void Tell(byte[] to)
    {
        double a = minutes % 720 * Math.PI / 360, b = minutes % 60 * Math.PI / 30;
        for (int d = 1; d <= 4; d++) Block(to, FaceX + (int)Math.Round(Math.Sin(b) * d), FaceY - (int)Math.Round(Math.Cos(b) * d), 0x2a2320);
        for (int d = 1; d <= 3; d++) Block(to, FaceX + (int)Math.Round(Math.Sin(a) * d), FaceY - (int)Math.Round(Math.Cos(a) * d), 0xb03a2e);
        Block(to, FaceX, FaceY, 0x2a2320);
        bool tall = Pose == "sit" || Pose == "box"; // then his hat is up there, and the numbers keep to the side of it
        if (count >= 0) { string n = count.ToString(CultureInfo.InvariantCulture); if (tall) Number(to, n, n.Length == 1 ? 25 : 24, 5, 0xffc53d, n.Length == 1 ? 2 : 1); else Number(to, n, n.Length == 1 ? 32 : 27, 3, 0xffc53d, 2); }
        else if (partying)
        {
            var t = Dates.Clock(); string year = (t.Month > 6 ? t.Year + 1 : t.Year).ToString(CultureInfo.InvariantCulture);
            if (tall) { Number(to, year.Substring(0, 2), 24, 3, 0xffc53d, 1); Number(to, year.Substring(2), 24, 12, 0xffc53d, 1); } else Number(to, year, 24, 1, 0xffc53d, 2);
        }
    }

    void Drop(byte[] p, byte[] to, int i, bool glows, double s) // s: how thick it is, for fog on its way
    {
        int a = p[i + 3]; if (a == 0) return;
        for (int k = 0; k < 3; k++)
        {
            int light = glows ? 256 : (256 + lightOut[k]) / 2;
            to[i + k] = (byte)Math.Min(255, s == 1 ? p[i + k] * light / 256 + to[i + k] * (255 - a) / 255 : p[i + k] * s * light / 256 + to[i + k] * (255 - a * s) / 255);
        }
    }
}

// New versions come from the project's page on GitHub. Each is signed with a key that only its author has, and he takes nothing else.
static class Updates
{
    public const string Version = "1.4.0";
    const string Home = "https://github.com/ksaulnivr/KonaWidget/releases/";
    const string Key = "<RSAKeyValue><Modulus>mbOEQ66PSKhVsx9btjt81wPIowcjfvA3JpwbX5eImj4H7b/VCi9lSQAvpU2REX5UTXFe8XjqfkCOgcz2jWwRFZb4g6CG6qa1bnDQfiNaKhwE5MxoYc4WxEUKR3AjlLTIocCNajR/SnPTVvuT4/828LA0GgI+bJIA2wt6/32n4G7MG4P9dq9W1eouirpAiilKP3gKkKQupN5DoIVAn/PyaoaC1ifrTB4L5WSe2JEsRjdPbD60XvuZ7UMFI0iwSxtUBRSe4XPzJklUzJeZLVO0kj8DncssVMwYWV7f3E5qcgKVtteXPE7xL6+ZMSbGGvd0ku70rt/ouKCRbQ77Ihbs7Ztj4XFTBhsWYsRgMZeGdTD/xFhmN5FeWM7CkKyPNZudWlV7jkGHZALnMKcG/mfvcuM61wuO92nF1QPF6+a1EjuK1owi2rk8wQtCLNgMKzeIdgSjsxidzlxJdTO7w/4BZsFlJjU6wWveQKPqeuejugRGifjYjlVF+g5gwApTNJ+5</Modulus><Exponent>AQAB</Exponent></RSAKeyValue>";
    public static readonly string Exe = Application.ExecutablePath, Fresh = Exe + ".new",
        Previous = Path.Combine(Path.GetDirectoryName(Exe), Path.GetFileNameWithoutExtension(Exe) + " (previous).exe");

    // update.txt: the version, its size in bytes, its SHA-256 and the signature of those three, a line each
    public static string What(string version, string size, string hash) { return "KonaWidget\n" + version + "\n" + size + "\n" + hash; }

    // the version number of a newer one, downloaded and checked and waiting in Fresh; null if this is the newest. Throws if anything is amiss
    public static string Fetch(string except)
    {
        var p = Encoding.UTF8.GetString(Outside.Take(Home + "latest/download/update.txt", 4096, 60, Places)).Replace("\r", "").Split('\n'); if (p.Length < 4) throw new InvalidDataException("not a version note");
        using (var rsa = new RSACryptoServiceProvider())
        {
            rsa.PersistKeyInCsp = false; rsa.FromXmlString(Key);
            if (!rsa.VerifyData(Encoding.UTF8.GetBytes(What(p[0], p[1], p[2])), "SHA256", Convert.FromBase64String(p[3]))) throw new InvalidDataException("not signed by the author");
        }
        System.Version there = new System.Version(p[0]); int size = int.Parse(p[1], NumberStyles.None, CultureInfo.InvariantCulture);
        if (there <= new System.Version(Version) || p[0] == except) return null;
        var file = Outside.Take(Home + "download/v" + p[0] + "/KonaWidget.exe", Math.Min(size, 100 << 20), 1800, Places);
        if (file.Length != size || !Same(file, p[2])) throw new InvalidDataException("not the file that was signed");
        try { if (File.Exists(Fresh)) File.Delete(Fresh); using (var f = new FileStream(Fresh, FileMode.CreateNew, FileAccess.Write, FileShare.None)) { f.Write(file, 0, file.Length); f.Flush(true); } } catch { Clear(); throw; }
        Wanted = p[2];
        return p[0];
    }
    static readonly string[] Places = { "github.com", "githubusercontent.com" };
    static volatile string Wanted; // the fingerprint that was signed
    static bool Same(byte[] file, string hash) { using (var sha = SHA256.Create()) return string.Equals(BitConverter.ToString(sha.ComputeHash(file)).Replace("-", ""), hash, StringComparison.OrdinalIgnoreCase); }

    // Hours can go by between the download and a good moment to switch, so the file is checked again where it will be started from,
    // and held so that nobody can change or swap it until it is running.
    public static FileStream Hold(string exe, string hash = null)
    {
        FileStream f = null;
        for (int i = 0; f == null; i++) try { f = new FileStream(exe, FileMode.Open, FileAccess.Read, FileShare.Read); } catch (IOException) { if (i == 20) throw; Thread.Sleep(100); } // a virus scanner may be at it
        using (var sha = SHA256.Create()) if (string.Equals(BitConverter.ToString(sha.ComputeHash(f)).Replace("-", ""), hash ?? Wanted, StringComparison.OrdinalIgnoreCase)) return f;
        f.Dispose(); throw new InvalidDataException("changed since it was checked");
    }
    public static void Clear() { try { File.Delete(Fresh); } catch { } }
}

// A place of his own on a new computer: a folder, a line in the Start menu, and starting with Windows.
static class Setup
{
    static readonly string Folder = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "KonaWidget");
    static readonly string Link = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), "KonaWidget.lnk");
    const string RunKey = @"Software\Microsoft\Windows\CurrentVersion\Run", RunName = "KonaWidget";
    public static readonly string Exe = Path.Combine(Folder, "KonaWidget.exe"), Settings = Path.Combine(Folder, "settings.txt");

    static bool Home { get { return string.Equals(Updates.Exe, Exe, StringComparison.OrdinalIgnoreCase); } }
    // where any website can leave a file: nothing there may start with Windows
    public static bool Exposed
    {
        get
        {
            string here = Path.GetDirectoryName(Updates.Exe), temp = Path.GetTempPath();
            return Path.GetPathRoot(here) == here || string.Equals(here, Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), StringComparison.OrdinalIgnoreCase) || string.Equals(Path.GetFileName(here), "Downloads", StringComparison.OrdinalIgnoreCase)
                || (here + "\\").StartsWith(temp, StringComparison.OrdinalIgnoreCase);
        }
    }
    // can everyone who uses this computer change what is in there? Folders outside your own are often like that
    static bool Shared(string folder)
    {
        try
        {
            const System.Security.AccessControl.FileSystemRights Change = System.Security.AccessControl.FileSystemRights.CreateFiles | System.Security.AccessControl.FileSystemRights.Delete;
            foreach (System.Security.AccessControl.FileSystemAccessRule r in Directory.GetAccessControl(folder).GetAccessRules(true, true, typeof(System.Security.Principal.SecurityIdentifier)))
                if (r.AccessControlType == System.Security.AccessControl.AccessControlType.Allow && (r.FileSystemRights & Change) != 0 && Array.IndexOf(new[] { "S-1-1-0", "S-1-5-11", "S-1-5-32-545" }, r.IdentityReference.Value) >= 0) return true; // everyone, anyone signed in, users
        }
        catch { }
        return false;
    }

    // among other people's files?
    public static bool Homeless
    {
        get
        {
            if (Home) return false;
            string here = Path.GetDirectoryName(Updates.Exe);
            try { foreach (var f in Directory.GetFileSystemEntries(here)) { string n = Path.GetFileName(f); if (f != Updates.Exe && f != Updates.Previous && f != Updates.Fresh && n != "settings.txt" && n != "desktop.ini") return true; } } catch { }
            return Exposed || Shared(here);
        }
    }

    // a fresh download opened by someone who already has him: start the one they have, brought up to this version
    public static bool LivesElsewhere()
    {
        try
        {
            if (Home || CatWindow.His(Path.Combine(Path.GetDirectoryName(Updates.Exe), "settings.txt")) || !File.Exists(Exe) || !File.Exists(Settings)) return false;
            if (new System.Version(FileVersionInfo.GetVersionInfo(Exe).FileVersion) < Assembly.GetExecutingAssembly().GetName().Version) try { Copy(); } catch (IOException) { } // he is running; he'll update himself
            Process.Start(new ProcessStartInfo(Exe) { UseShellExecute = false, WorkingDirectory = Folder }); return true;
        }
        catch { return false; }
    }

    static void Copy() { string half = Exe + ".new"; File.WriteAllBytes(half, File.ReadAllBytes(Updates.Exe)); if (File.Exists(Exe)) File.Delete(Exe); File.Move(half, Exe); }
    public static void MoveIn() { Directory.CreateDirectory(Folder); Copy(); }
    public static void MoveOut() { foreach (var f in new[] { Exe, Exe + ".new", Settings, Link }) try { File.Delete(f); } catch { } try { Directory.Delete(Folder); } catch { } }

    public static bool Starts(string exe) { using (var k = Registry.CurrentUser.OpenSubKey(RunKey)) return k != null && string.Equals(k.GetValue(RunName) as string, "\"" + exe + "\"", StringComparison.OrdinalIgnoreCase); }
    public static void Start(string exe, bool on) { using (var k = Registry.CurrentUser.CreateSubKey(RunKey)) if (on) k.SetValue(RunName, "\"" + exe + "\""); else k.DeleteValue(RunName, false); }

    public static void AddLink()
    {
        var link = (Native.IShellLink)new Native.ShellLink(); link.SetPath(Exe); link.SetWorkingDirectory(Folder); link.SetDescription("A cat for your taskbar");
        ((System.Runtime.InteropServices.ComTypes.IPersistFile)link).Save(Link, true); Marshal.ReleaseComObject(link);
    }

    // ---- in Windows' list of apps, where he can be removed like any other
    const string AppKey = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\KonaWidget";
    static string Remover { get { return "\"" + Updates.Exe + "\" remove"; } }
    public static void List() // at every start, so the version there is the right one
    {
        if (Exposed) return; // Windows would run whatever has his name there by then
        using (var k = Registry.CurrentUser.CreateSubKey(AppKey))
        {
            k.SetValue("DisplayName", "KonaWidget"); k.SetValue("DisplayVersion", Updates.Version); k.SetValue("Publisher", "KonaWidget"); k.SetValue("DisplayIcon", "\"" + Updates.Exe + "\"");
            k.SetValue("InstallLocation", Path.GetDirectoryName(Updates.Exe)); k.SetValue("UninstallString", Remover); k.SetValue("QuietUninstallString", Remover + " quietly");
            k.SetValue("EstimatedSize", (int)(new FileInfo(Updates.Exe).Length / 1024), RegistryValueKind.DWord); k.SetValue("NoModify", 1, RegistryValueKind.DWord); k.SetValue("NoRepair", 1, RegistryValueKind.DWord);
            if (k.GetValue("InstallDate") == null) k.SetValue("InstallDate", DateTime.Now.ToString("yyyyMMdd", CultureInfo.InvariantCulture));
        }
    }

    // Only what is his goes. Whatever else is in the folder stays, and then so does the folder.
    public static void Remove(bool quietly)
    {
        try { Native.SetProcessDpiAwarenessContext(new IntPtr(-4)); } catch { }
        Application.EnableVisualStyles();
        if (!quietly) using (var front = new Form { TopMost = true })
            if (MessageBox.Show(front, "Remove KonaWidget from this computer?\n\nHe'll leave your taskbar, and the birthday and city you told him are deleted too.", "KonaWidget", MessageBoxButtons.YesNo, MessageBoxIcon.Question, MessageBoxDefaultButton.Button2) != DialogResult.Yes) return;
        SendAway();
        string here = Path.GetDirectoryName(Updates.Exe);
        try { if (Starts(Updates.Exe)) Start(Updates.Exe, false); } catch { }
        try { if (Home || !File.Exists(Exe)) File.Delete(Link); } catch { }
        foreach (var f in new[] { Path.Combine(here, "settings.txt"), Path.Combine(here, "KonaWidget settings.txt") }) try { if (CatWindow.His(f)) File.Delete(f); } catch { }
        foreach (var f in new[] { Updates.Previous, Updates.Fresh }) try { File.Delete(f); } catch { }
        try { bool mine; using (var k = Registry.CurrentUser.OpenSubKey(AppKey)) mine = k != null && string.Equals(k.GetValue("UninstallString") as string, Remover, StringComparison.OrdinalIgnoreCase); if (mine) Registry.CurrentUser.DeleteSubKey(AppKey, false); } catch { }
        // a program can't delete itself while it runs, so Windows' command line does it a moment later; the names go along as variables, so nothing in them can be taken for a command
        string system = Environment.GetFolderPath(Environment.SpecialFolder.System);
        var last = new ProcessStartInfo(Path.Combine(system, "cmd.exe"), "/d /v:off /c for /l %i in (1,1,30) do if exist \"%KONA_EXE%\" (del /f /q \"%KONA_EXE%\" & if exist \"%KONA_EXE%\" \"%KONA_SYS%\\ping.exe\" -n 2 127.0.0.1) else (rd \"%KONA_DIR%\" & exit)") { UseShellExecute = false, CreateNoWindow = true, WorkingDirectory = system };
        last.EnvironmentVariables["KONA_EXE"] = Updates.Exe; last.EnvironmentVariables["KONA_DIR"] = here; last.EnvironmentVariables["KONA_SYS"] = system;
        try { Process.Start(last).Dispose(); } catch { }
    }

    // the one on the taskbar: asked to go, as Quit does, and after a few seconds made to
    static void SendAway()
    {
        int me = Process.GetCurrentProcess().Id;
        foreach (var p in Process.GetProcesses())
            using (p) try
            {
                if (p.Id == me || !p.ProcessName.StartsWith(Path.GetFileNameWithoutExtension(Updates.Exe), StringComparison.OrdinalIgnoreCase) || !string.Equals(p.MainModule.FileName, Updates.Exe, StringComparison.OrdinalIgnoreCase)) continue;
                for (int i = 0; i < 10 && !p.HasExited; i++) { Native.AskToClose(p.Id, "KonaWidget"); p.WaitForExit(500); }
                if (!p.HasExited) { p.Kill(); p.WaitForExit(5000); }
            }
            catch { } // not one of ours to look at
    }

    // the file he was opened from, once he has moved out of it; only if it is the very same one
    public static bool Tidy(string old)
    {
        try { if (Home && File.Exists(old) && !string.Equals(old, Exe, StringComparison.OrdinalIgnoreCase) && Hash(old) == Hash(Exe)) File.Delete(old); return true; } catch { return false; }
    }
    public static string Hash(string file) { using (var sha = SHA256.Create()) using (var f = File.OpenRead(file)) return BitConverter.ToString(sha.ComputeHash(f)).Replace("-", ""); }
}

// news.txt: a version number on a line, then what is new in it, a line each starting with a dash; the newest version first
static class News
{
    public static List<string> Since(string seen)
    {
        var all = new List<string>(); System.Version from, at = null; if (!System.Version.TryParse(seen, out from)) from = new System.Version(1, 0, 0);
        using (var r = new StreamReader(Assembly.GetExecutingAssembly().GetManifestResourceStream("news.txt"), Encoding.UTF8))
            for (string l; (l = r.ReadLine()) != null; )
                if (l.StartsWith("- ")) { if (at != null && at > from && at <= new System.Version(Updates.Version)) all.Add(l.Substring(2).Trim()); }
                else if (l.Trim() != "") at = new System.Version(l.Trim());
        return all;
    }
    // the newest there is to tell, for the menu
    public static List<string> Latest()
    {
        var all = new List<string>(); int versions = 0;
        using (var r = new StreamReader(Assembly.GetExecutingAssembly().GetManifestResourceStream("news.txt"), Encoding.UTF8))
            for (string l; (l = r.ReadLine()) != null; ) if (l.StartsWith("- ")) all.Add(l.Substring(2).Trim()); else if (l.Trim() != "" && ++versions > 1) break;
        return all;
    }
}

// What's new, in a speech bubble over his head. It pops up out of him, stays until it is clicked, and goes back in.
class Bubble : Form
{
    static readonly Color Paper = Color.FromArgb(0xff, 0xf6, 0xe0), Edge = Color.FromArgb(0x33, 0x36, 0x42), Shade = Color.FromArgb(0xec, 0xdc, 0xb8), Ink = Color.FromArgb(0x2b, 0x2d, 0x37), Paw = Color.FromArgb(0xc9, 0x6f, 0x4a);
    static readonly string[] Print = { "..#.#..", "..#.#..", "#.....#", "#.###.#", ".#####.", ".#####." };
    const int Tail = 5; static readonly double[] Grow = { .2, .5, .8, 1.04, 1 };
    readonly int u; readonly Font bold, plain; readonly string title; readonly List<string> lines; readonly int[] tops; readonly int button; // u: screen pixels per block
    readonly int w, h; int tip; int step; bool leaving; readonly System.Windows.Forms.Timer timer = new System.Windows.Forms.Timer { Interval = 45 };

    public Bubble(string title, List<string> lines, int block, float dpi)
    {
        this.title = title; this.lines = lines; u = Math.Max(3, Math.Min(5, Math.Max(block, (int)Math.Round(3 * dpi / 96)))); float k = dpi / 96;
        bold = new Font("Segoe UI", 16 * k, FontStyle.Bold, GraphicsUnit.Pixel); plain = new Font("Segoe UI", 14 * k, GraphicsUnit.Pixel);
        Text = "What's new"; AccessibleName = title + ". " + string.Join(" ", lines); FormBorderStyle = FormBorderStyle.None; ShowInTaskbar = false; StartPosition = FormStartPosition.Manual; DoubleBuffered = true; BackColor = Paper; Cursor = Cursors.Hand;
        int wide = (int)(270 * k), y = 4 * u + TextRenderer.MeasureText(title, bold).Height + u; tops = new int[lines.Count];
        for (int i = 0; i < lines.Count; i++) { tops[i] = y; y += TextRenderer.MeasureText(lines[i], plain, new Size(wide, 9999), TextFormatFlags.WordBreak | TextFormatFlags.NoPrefix).Height + 2 * u; }
        button = y + u; y = button + TextRenderer.MeasureText("OK", plain).Height + 5 * u;
        w = (wide + 15 * u) / u + 1; h = y / u + 1; ClientSize = new Size(w * u, (h + Tail) * u); tip = w / 2; Reshape();
        timer.Tick += delegate { if (leaving) { if (--step < 0) { timer.Stop(); Close(); return; } } else if (step < Grow.Length - 1) step++; else { timer.Stop(); } Reshape(); Invalidate(); };
        Click += delegate { Withdraw(); };
    }
    protected override bool ShowWithoutActivation { get { return true; } }
    protected override CreateParams CreateParams { get { var p = base.CreateParams; p.ExStyle |= 0x80 | 0x8 | 0x8000000; return p; } }
    protected override void OnShown(EventArgs e) { base.OnShown(e); timer.Start(); }
    protected override void OnFormClosed(FormClosedEventArgs e) { timer.Dispose(); bold.Dispose(); plain.Dispose(); base.OnFormClosed(e); }
    void Withdraw() { if (leaving) return; leaving = true; step = Grow.Length - 2; timer.Start(); }

    // over his head, and never off the side of the screen
    public void Sit(Rectangle him, Rectangle screen)
    {
        int x = him.Left + him.Width * 6 / 10, left = Math.Max(screen.Left + 4, Math.Min(screen.Right - Width - 4, x - Width / 2));
        tip = Math.Max(6, Math.Min(w - 7, (x - left) / u)); Location = new Point(left, Math.Max(screen.Top, him.Top - Height + 4 * u)); Reshape(); Invalidate();
    }

    // the bubble in blocks as it is now: rows from the top, each a first and last column
    List<int[]> Rows()
    {
        double g = Grow[Math.Max(0, step)]; int ww = Math.Min(w, (int)Math.Round(w * g)), hh = Math.Min(h, (int)Math.Round(h * g)), x0 = (int)Math.Round((tip - 1) * (1 - ww / (double)w)), y0 = h - hh; var rows = new List<int[]>();
        for (int y = 0; y < hh; y++) { int d = Math.Min(y, hh - 1 - y), cut = d == 0 ? 3 : d == 1 ? 2 : d == 2 ? 1 : 0; rows.Add(new[] { y0 + y, x0 + cut, x0 + ww - 1 - cut }); }
        for (int y = 0; y < Tail; y++) rows.Add(new[] { h + y, tip - (Tail - 1 - y) / 2 - (y == Tail - 1 ? 0 : 1), tip + (Tail - 1 - y) / 2 });
        return rows;
    }
    void Reshape()
    {
        var path = new System.Drawing.Drawing2D.GraphicsPath(System.Drawing.Drawing2D.FillMode.Winding); foreach (var r in Rows()) path.AddRectangle(new Rectangle(r[1] * u, r[0] * u, (r[2] - r[1] + 1) * u, u));
        var old = Region; Region = new Region(path); path.Dispose(); if (old != null) old.Dispose();
    }
    protected override void OnPaint(PaintEventArgs e)
    {
        var rows = Rows(); var g = e.Graphics; var inside = new HashSet<long>(); foreach (var r in rows) for (int x = r[1]; x <= r[2]; x++) inside.Add(((long)r[0] << 32) | (uint)x);
        Func<int, int, bool> on = (x, y) => inside.Contains(((long)y << 32) | (uint)x);
        using (var paper = new SolidBrush(Paper)) using (var edge = new SolidBrush(Edge)) using (var shade = new SolidBrush(Shade)) using (var paw = new SolidBrush(Paw))
        {
            g.FillRectangle(paper, ClientRectangle);
            foreach (var r in rows) for (int x = r[1]; x <= r[2]; x++)
                {
                    int y = r[0]; bool rim = !on(x - 1, y) || !on(x + 1, y) || !on(x, y - 1) || !on(x, y + 1);
                    if (rim) g.FillRectangle(edge, x * u, y * u, u, u); else if (y < h && (!on(x, y + 2) || !on(x + 2, y))) g.FillRectangle(shade, x * u, y * u, u, u);
                }
            if (step != Grow.Length - 1 || leaving) return;
            int left = 5 * u; TextRenderer.DrawText(g, title, bold, new Point(left - u, 4 * u), Ink, Paper, TextFormatFlags.NoPrefix);
            for (int i = 0; i < lines.Count; i++)
            {
                int v = Math.Max(2, u * 2 / 3), py = tops[i] + (plain.Height - 6 * v) / 2 + 1;
                for (int y = 0; y < Print.Length; y++) for (int x = 0; x < Print[y].Length; x++) if (Print[y][x] == '#') g.FillRectangle(paw, left + x * v, py + y * v, v, v);
                TextRenderer.DrawText(g, lines[i], plain, new Rectangle(left + 6 * u, tops[i], w * u - left - 9 * u, 9999), Ink, Paper, TextFormatFlags.WordBreak | TextFormatFlags.NoPrefix);
            }
            var word = TextRenderer.MeasureText("OK", plain); int bw = (word.Width + 6 * u) / u * u, bh = (word.Height + 2 * u) / u * u, bx = w * u - bw - 5 * u;
            g.FillRectangle(edge, bx + u, button, bw - 2 * u, bh); g.FillRectangle(edge, bx, button + u, bw, bh - 2 * u); using (var face = new SolidBrush(Paw)) g.FillRectangle(face, bx + u, button + u, bw - 2 * u, bh - 2 * u);
            TextRenderer.DrawText(g, "OK", plain, new Rectangle(bx, button, bw, bh), Color.White, Paw, TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter);
        }
    }
}

// How one version passes him to the next. The new one starts unseen, gets as far as drawing him, and says it is ready; the old one leaves
// only once the new one is on screen. If that never happens, the old one puts itself back.
class Handover
{
    EventWaitHandle ready, go, shown; Process next; DateTime until; string version;
    public bool Moving; public string Original; // he is moving into his own folder; the file he was opened from
    public int Ears = -1; // where they are, if he is down behind the taskbar
    public string Pose, TryPose, TryWeather, TryTime; public DateTime Began; public double NextPose, Snow, Wet;

    void Open(string name) { ready = Event(name + "-ready"); go = Event(name + "-go"); shown = Event(name + "-shown"); }
    static EventWaitHandle Event(string name) { return new EventWaitHandle(false, EventResetMode.ManualReset, name); }
    static string Word(string s) { return s ?? "-"; }
    static string Word(double d) { return d.ToString("R", CultureInfo.InvariantCulture); }

    // ---- the old one
    public void Start(string v)
    {
        string name = "KonaWidget-" + Guid.NewGuid().ToString("N"); version = v; Open(name);
        try { File.Replace(Updates.Fresh, Updates.Exe, Updates.Previous, true); } catch { if (!File.Exists(Updates.Exe)) Undo(); throw; }
        try { using (Updates.Hold(Updates.Exe)) Launch(name, Updates.Exe); } catch { Undo(); throw; } // only once the file is let go of: while it is held, the old one can't be put back
    }
    public void Move()
    {
        string name = "KonaWidget-" + Guid.NewGuid().ToString("N"); Moving = true; Open(name); using (Updates.Hold(Setup.Exe, Setup.Hash(Updates.Exe))) Launch(name, Setup.Exe);
    }
    void Launch(string name, string exe)
    {
        try
        {
            next = Process.Start(new ProcessStartInfo(exe, string.Join(" ", "after", name, Began.Ticks.ToString(CultureInfo.InvariantCulture), Pose, Word(NextPose), Word(TryPose), Word(TryWeather), Word(TryTime), Word(Snow), Word(Wet)) + " " + (Moving ? "\"" + Updates.Exe + "\"" : "-") + " " + Ears.ToString(CultureInfo.InvariantCulture))
                { UseShellExecute = false, WorkingDirectory = Path.GetDirectoryName(exe) });
            until = DateTime.UtcNow.AddSeconds(45);
        }
        catch (Exception e) { throw new InvalidOperationException("the new version doesn't start here", e); }
    }
    public bool GaveUp { get { return next.HasExited && next.ExitCode == 0; } } // it was fine, but there was never a good moment
    public bool Ready { get { return ready.WaitOne(0) && !next.HasExited; } }
    public bool Failed { get { return next.HasExited || (!ready.WaitOne(0) && DateTime.UtcNow > until); } }
    public bool Finish() { go.Set(); return shown.WaitOne(3000); }
    public string Undo()
    {
        if (next != null && !next.HasExited) try { next.Kill(); next.WaitForExit(5000); } catch { }
        if (Moving) { Setup.MoveOut(); return null; }
        for (int i = 0; ; i++) // a file can stay busy for a moment after its program ends
            try { if (File.Exists(Updates.Previous)) { File.Delete(Updates.Exe); File.Move(Updates.Previous, Updates.Exe); } break; }
            catch { if (i == 20) break; Thread.Sleep(100); }
        return version;
    }

    // ---- the new one
    public static Handover Read(string[] a)
    {
        if (a.Length < 10 || a[0] != "after") return null;
        try
        {
            Func<int, string> word = i => a[i] == "-" ? null : a[i]; Func<int, double> number = i => double.Parse(a[i], CultureInfo.InvariantCulture);
            var h = new Handover { Began = new DateTime(long.Parse(a[2], CultureInfo.InvariantCulture), DateTimeKind.Utc), Pose = a[3], NextPose = number(4), TryPose = word(5), TryWeather = word(6), TryTime = word(7), Snow = number(8), Wet = number(9), Original = a.Length > 10 ? word(10) : null, Ears = a.Length > 11 ? (int)number(11) : -1 }; // the first ten stay as they are: older versions send them
            if (Array.Find(Habits.Poses, p => p[0] == h.Pose) == null) h.Pose = "lie"; // one this version doesn't have
            if (h.TryWeather != null && Array.IndexOf(new[] { "clear", "cloudy", "rain", "storm", "snow", "fog", "wind" }, h.TryWeather) < 0) h.TryWeather = null;
            if (h.TryTime != null && Array.IndexOf(new[] { "dawn", "morning", "noon", "dusk", "night" }, h.TryTime) < 0) h.TryTime = null;
            if (Math.Abs((DateTime.UtcNow - h.Began).TotalDays) > 3650) h.Began = DateTime.UtcNow;
            if (h.TryPose != null && Array.Find(Habits.Poses, p => p[0] == h.TryPose) == null) h.TryPose = null;
            h.Open(a[1]); h.until = DateTime.UtcNow.AddMinutes(10); return h;
        }
        catch { return null; }
    }
    public void SayReady() { ready.Set(); }
    public bool MayShow { get { return go.WaitOne(0); } }
    public void SayShown() { shown.Set(); }
    public bool Forgotten { get { return DateTime.UtcNow > until; } }
}

// His menu, and the menus that open out of it: none of them reaches below Floor, the top of him. Opened from the icon by the clock there is no such floor.
class AboveMenu : ContextMenuStrip
{
    public static int Floor = int.MaxValue;
    public static int Fit(int y, int height, int x) { return Floor == int.MaxValue ? y : Math.Max(Screen.FromPoint(new Point(x, Floor)).WorkingArea.Top, Math.Min(y, Floor - height)); }
    protected override void OnClosed(ToolStripDropDownClosedEventArgs e) { base.OnClosed(e); Floor = int.MaxValue; }
}
class AboveItem : ToolStripMenuItem
{
    public AboveItem(string text) : base(text) { }
    protected override Point DropDownLocation { get { var p = base.DropDownLocation; return HasDropDownItems ? new Point(p.X, AboveMenu.Fit(p.Y, DropDown.GetPreferredSize(Size.Empty).Height, p.X)) : p; } }
}

class CatWindow : Form
{
    static readonly int[] Sizes = { 240, 360, 480, 640 }, Blocks = { 3, 5, 7, 9 };
    static readonly string[] Names = { "Small", "Medium", "Large", "Extra large" };
    string settingsPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "settings.txt");
    readonly System.Windows.Forms.Timer tick = new System.Windows.Forms.Timer { Interval = 30 };
    readonly System.Windows.Forms.Timer watch = new System.Windows.Forms.Timer { Interval = 700 };
    readonly Stopwatch clock = Stopwatch.StartNew(); double head; // head: how long he had been here when this version took over
    double Now { get { return head + clock.Elapsed.TotalSeconds; } }
    Handover from, to; // the version he comes from, until it has gone; the one he is going to
    readonly NotifyIcon tray = new NotifyIcon();
    readonly AboveMenu menu = new AboveMenu();
    Scene scene;
    string pinned; // the scene picked by hand, or null to go by the date
    bool weatherOn; Place city; // the city whose weather he has
    string pose = "lie"; double nextPose; readonly Random chance = new Random();
    string tryWeather, tryTime, tryPose; // picked from the menu to have a look; forgotten when he is closed
    volatile Report report; volatile bool asking; bool failed; DateTime nextAsk;
    readonly byte[] picture = new byte[ClipFile.Bytes], last = new byte[ClipFile.Bytes]; // now, and what the previous scene looked like as it left
    double changedAt = double.MinValue;
    int block, width, height; // screen pixels per block, and the window they make
    int[] screenPixels;
    IntPtr memDc, dib, bits, oldBitmap;
    int size = 360, centreX = int.MinValue, dragOffset;
    Point pressedAt;
    bool pressed, dragging, clickThrough, hiddenForFullscreen;

    public CatWindow() : this(null) { }
    public CatWindow(Handover before)
    {
        from = before;
        if (from != null)
        {
            head = Math.Max(0, (DateTime.UtcNow - from.Began).TotalSeconds) - clock.Elapsed.TotalSeconds;
            pose = from.Pose; nextPose = from.NextPose; tryPose = from.TryPose; tryWeather = from.TryWeather; tryTime = from.TryTime; playSnow = from.Snow; playWet = from.Wet; playedAt = Now;
            if (from.Ears >= 0 && from.Ears <= ClipFile.W - 19) { down = true; sunk = 1; earsAt = from.Ears; }
        }
        Updates.Clear();
        Text = "KonaWidget";
        FormBorderStyle = FormBorderStyle.None;
        ShowInTaskbar = false;
        StartPosition = FormStartPosition.Manual;
        LoadSettings();
        BuildMenu();
        Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        tray.Icon = Icon; tray.Text = "KonaWidget"; tray.ContextMenuStrip = menu; tray.Visible = from == null;
        tick.Tick += delegate { Advance(); };
        watch.Tick += delegate { CheckFullscreen(); if (from == null && Program.Claim() && original != null && (Setup.Tidy(original) || ++tidied > 20)) original = null; Listed(); AskWeather(); Play(); ChooseScene(); if (to == null && from == null) ChoosePose(); TakeOver(); if (!quitting) KeepNew(); if (!quitting) TellNews(); };
        SystemEvents.DisplaySettingsChanged += OnDisplayChanged;
        SystemEvents.UserPreferenceChanged += OnPreferenceChanged;
    }

    protected override CreateParams CreateParams
    {
        get
        {
            var p = base.CreateParams;
            p.ExStyle |= 0x80000 | 0x80 | 0x8 | 0x8000000; // layered, tool window, topmost, never takes focus
            if (clickThrough || from != null) p.ExStyle |= 0x20;
            return p;
        }
    }
    protected override bool ShowWithoutActivation { get { return true; } }

    protected override void OnLoad(EventArgs e)
    {
        base.OnLoad(e);
        SetSize(size);
        tick.Start(); watch.Start();
        if (Dates.Birthday == 0 && from == null) BeginInvoke((Action)SetBirthday); // someone new; if they close the box he asks again next time
    }

    // ---------------------------------------------------------------- picture
    void SetSize(int s)
    {
        size = s; block = Blocks[Array.IndexOf(Sizes, s)]; width = ClipFile.W * block; height = ClipFile.H * block;
        FreeBitmap();
        screenPixels = new int[width * height];
        var bi = new Native.BITMAPINFO { size = 40, width = width, height = -height, planes = 1, bitCount = 32 };
        memDc = Native.CreateCompatibleDC(IntPtr.Zero);
        dib = Native.CreateDIBSection(memDc, ref bi, 0, out bits, IntPtr.Zero, 0);
        oldBitmap = Native.SelectObject(memDc, dib);
        ChooseScene();
        Place(); Draw();
    }

    // the scene picked by hand, or the one for today, in today's weather and light. Weather and light change around him; a new place dissolves in over the old, and he stays where he is
    // quick: picked from the menu, so someone is waiting to see it
    bool hurry;
    void ChooseScene(bool quick = false)
    {
        bool trying = tryWeather != null || tryTime != null; // holidays keep their own weather, so to try some out he goes to an everyday spot
        var today = Dates.Clock().Date; if (quick) Rise(); string want = pinned != null && (!trying || Scene.Everyday(pinned)) ? pinned : trying ? Dates.SpotFor(today) : Dates.SceneFor(today);
        var mood = MoodNow(); double now = Now; hurry |= quick;
        if (scene != null && scene.Key == want && (scene.Stage == Dates.Stage(want, today) || !Scene.Everyday(want)))
        {
            if (scene.Change(mood, now, hurry || tryWeather != null) && !scene.Turning) hurry = false;
            return;
        }
        if (scene == null && from == null) NextPose(want, mood);
        leaving = scene; scene = new Scene(want, mood, leaving == null ? tryPose ?? pose : leaving.Pose);
        if (leaving != null) { leaving.Quiet = true; scene.Continue(leaving, now); changedAt = moment = now; blendFor = 1.6; } else scene.MoveTo(now);
        dissolving = true;
    }
    Scene leaving; // the place he was in until just now

    static bool Freezing(string key, Mood mood) { return mood.Cold && Array.Find(Scene.All, s => s[0] == key)[4] == "out"; }
    void NextPose(string key, Mood mood) { double minutes; pose = Habits.Next(scene == null ? "" : pose, mood.Time, Freezing(key, mood), chance, out minutes); nextPose = Now + minutes * 60; }

    void ChoosePose()
    {
        if (scene == null || hiddenForFullscreen || pressed || sunk > 0 || scene.Occupied) return;
        double now = Now;
        if (tryPose == null && (now >= nextPose || !Habits.Suits(pose, Freezing(scene.Key, scene.Mood)))) NextPose(scene.Key, scene.Mood);
        if (tryPose == null && scene.Key == "newyear" && Dates.StayUp(Dates.Clock())) { pose = "lie"; nextPose = now + 600; } // not to be slept through
        if ((tryPose ?? pose) == scene.Pose) return;
        scene.Settle(tryPose ?? pose, now);
    }

    // he watches the mouse while it moves about near him, and loses interest a few seconds after it stops
    Point mouse; double mouseMoved = -100;
    bool WatchMouse(double now)
    {
        var c = Cursor.Position;
        if (c != mouse) { mouse = c; mouseMoved = now; }
        double x = (c.X - Left) / (double)block, y = (c.Y - Top) / (double)block, dx = c.X - Left - width / 2, dy = c.Y - Top - height / 2, near = Math.Max(500, width * 1.6);
        bool on = now - mouseMoved < 4 && dx * dx + dy * dy < near * near; if (leaving != null) leaving.Watch(on, x, y, now);
        return scene.Watch(on, x, y, now);
    }

    Mood MoodNow()
    {
        var r = weatherOn && city != null ? report : null;
        if (r != null && DateTime.UtcNow - r.Utc > TimeSpan.FromHours(3)) r = null; // too old to believe
        // without a city, the sun of the middle of the time zone will do
        double lat = city == null ? 40 : city.Lat, lon = city == null ? TimeZoneInfo.Local.BaseUtcOffset.TotalHours * 15 : city.Lon;
        var m = new Mood { Weather = tryWeather ?? (r == null ? "clear" : r.Kind), Time = tryTime ?? Dates.TimeOfDay(DateTime.UtcNow, lat, lon) };
        m.Cold = m.Weather == "snow" || (tryWeather == null && r != null && r.TempC <= 2);
        double height, turn; Dates.Sun(DateTime.UtcNow, lat, lon, out height, out turn);
        if (tryWeather != null) { m.Snow = (int)Math.Ceiling(playSnow); m.Puddles = (int)Math.Ceiling(playWet); m.Rainbow = playWet > 0 && playSnow == 0 && (m.Weather == "clear" || m.Weather == "cloudy" || m.Weather == "wind"); }
        else if (r != null)
        {
            double dry = r.DryHours + (DateTime.UtcNow - r.Utc).TotalHours;
            m.Snow = r.SnowCm < .5 ? 0 : r.SnowCm < 3 ? 1 : r.SnowCm < 8 ? 2 : r.SnowCm < 20 ? 3 : 4;
            if (!r.Wet) m.Puddles = dry <= 1 ? 3 : dry <= 2.5 ? 2 : dry <= 4 ? 1 : 0;
            m.Rainbow = (m.Weather == "clear" || m.Weather == "cloudy" || m.Weather == "wind") && dry <= 1.25 && height > 3 && height < 42; // the sun has to be out, and not too high
        }
        if (m.Weather == "snow") m.Snow = Math.Max(1, m.Snow);
        m.Moon = Dates.Moon(DateTime.UtcNow); m.South = lat < 0; m.Shower = Dates.Shower(Dates.Clock());
        return m;
    }

    // with weather picked from the menu, hours go by in seconds: the snow gets deeper while he watches, melts, puddles dry
    double playSnow, playWet, playedAt;
    void Play()
    {
        double now = Now, dt = Math.Min(5, now - playedAt); playedAt = now;
        if (tryWeather == null) { playSnow = playWet = 0; return; }
        playSnow = tryWeather == "snow" ? Math.Min(4, Math.Max(.5, playSnow + dt / 20)) : Math.Max(0, playSnow - dt / 20);
        playWet = tryWeather == "rain" || tryWeather == "storm" ? 3 : Math.Max(0, playWet - dt / 20);
    }

    // every half hour, and five minutes after a failure
    void AskWeather()
    {
        if (!weatherOn || city == null || asking || DateTime.UtcNow < nextAsk) return;
        asking = true; var c = city;
        ThreadPool.QueueUserWorkItem(delegate
        {
            Report r = null;
            try { r = Outside.Now(c.Lat, c.Lon); } catch { }
            if (c == city) { if (r != null) { var was = report; if (was != null && was.Wet && !r.Wet && r.Utc - was.Utc < TimeSpan.FromHours(1)) r.DryHours = Math.Min(r.DryHours, .5); report = r; } failed = r == null; nextAsk = DateTime.UtcNow.AddMinutes(r == null ? 5 : 30); }
            asking = false;
        });
    }

    void Advance()
    {
        if (scene == null || hiddenForFullscreen) return;
        bool sliding = Slide(Now); if (sunk >= 1) { if (sliding) Draw(); return; } // all there is to see is his ears
        double now = moment = Now; bool changed = scene.MoveTo(now) | WatchMouse(now) | sliding | Ride(now);
        if (scene.Changed && (scene.Pose != "curl" || leaving != null)) scene.Changed = false; // he is just where the move left him
        if (scene.Changed) { scene.Changed = false; Buffer.BlockCopy(picture, 0, last, 0, last.Length); changedAt = now; blendFor = .4; dissolving = true; } // his first z's
        if (changed | dissolving) Draw();
    }

    // ---------------------------------------------------------------- out of the way
    // The arrow in the corner, there while the mouse is over him, sends him down behind the taskbar until only his ears show. A click on those brings him back. Their edges are silver, to show against a dark window.
    static readonly string[] Ears = { ".ss............ss.", ".aas..........saa.", "sabas........sabas", "abbbas......sabbba", "abbbaas....saabbba", ".aaaaccccccccaaaa.", "aaaaaaaaaaaaaaaaaa", "aaaaaaaaaaaaaaaaaa" };
    static readonly string[] Button = { ".eeeeeee.", "epppppppe", "epppppppe", "ep#####pe", "epp###ppe", "eppp#pppe", "epppppppe", "essssssse", ".eeeeeee." };
    const int ButtonX = 61, ButtonY = 3, Peek = 6; const double Slid = .7; // Slid: the part of the way he is out of sight, before his ears come up
    bool down; double sunk, arrow, ticked, overSince = -1, twitchAt; int earsAt, lift, twitch; bool onButton; // sunk: 0 here, 1 down
    readonly int[] shown = new int[ClipFile.W * ClipFile.H];

    void Duck()
    {
        if (down || scene == null) return;
        if (sunk == 0) switch (scene.Pose) { case "sit": earsAt = 36; break; case "curl": earsAt = 17; break; case "box": earsAt = 34; break; default: earsAt = 38; break; } // where his head is
        down = true; PassClicks(); if (bubble != null) bubble.Visible = false;
    }
    void Rise() { if (!down) return; down = false; PassClicks(); }

    static double Toward(double at, double goal, double by) { return at < goal ? Math.Min(goal, at + by) : Math.Max(goal, at - by); }
    // true if there is something new to draw
    bool Slide(double now)
    {
        double dt = Math.Min(.1, now - ticked), was = sunk, wasArrow = arrow; int wasLift = lift, wasTwitch = twitch; bool wasOn = onButton; ticked = now;
        sunk = Toward(sunk, down ? 1 : 0, dt / .75);
        if (was > 0 && sunk == 0 && bubble != null && !hiddenForFullscreen) bubble.Visible = true;
        var c = Cursor.Position; int x = (c.X - Left) / block, y = (c.Y - Top) / block; bool inside = Bounds.Contains(c) && from == null && !menu.Visible && !dragging;
        bool here = inside && sunk == 0 && !clickThrough && (OnButton(x, y) || (picture[(y * ClipFile.W + x) * 4 + 3] != 0));
        if (!here) overSince = -1; else if (overSince < 0) overSince = now;
        onButton = here && OnButton(x, y);
        arrow = Toward(arrow, sunk == 0 && here && now - overSince > .2 && (onButton || now - mouseMoved < 3) ? 1 : 0, dt / .15);
        bool overEars = inside && sunk >= 1 && x >= earsAt - 1 && x <= earsAt + Ears[0].Length && y >= ClipFile.H - Peek - 2;
        lift = (int)Toward(lift, overEars ? 2 : 0, 1);
        if (sunk >= 1) { if (now > twitchAt + .2) { twitch = 0; if (now > twitchAt + 6 + chance.NextDouble() * 400) { twitch = chance.Next(2) + 1; twitchAt = now; } } } else { twitch = 0; twitchAt = now; }
        var hand = onButton && arrow > 0 || overEars ? Cursors.Hand : Cursors.Default; if (Cursor != hand) Cursor = hand;
        return was != sunk || wasArrow != arrow || wasLift != lift || wasTwitch != twitch || wasOn != onButton;
    }
    static bool OnButton(int x, int y) { return x >= ButtonX && x < ButtonX + 9 && y >= ButtonY && y < ButtonY + 9; }

    // the picture as it is to be seen: him, or on his way down, or his ears; with the arrow over it
    void Compose()
    {
        int W = ClipFile.W, H = ClipFile.H; Buffer.BlockCopy(picture, 0, shown, 0, picture.Length);
        if (sunk > 0)
        {
            double q = Math.Min(1, sunk / Slid); int by = (int)Math.Round(H * q * q);
            for (int i = shown.Length - 1; i >= 0; i--) shown[i] = i >= by * W ? shown[i - by * W] : 0;
            int tall = sunk <= Slid ? 0 : (int)Math.Round(Peek * (sunk - Slid) / (1 - Slid)) + lift;
            for (int y = 0; y < tall; y++) for (int x = -1; x <= Ears[0].Length; x++)
                {
                    int at = (H - tall + y) * W + earsAt + x, col = x + (y < 2 && (twitch == 1 && x < 6 || twitch == 2 && x > 11) ? (twitch == 1 ? 1 : -1) : 0); char c = col < 0 || col >= Ears[0].Length ? '.' : Ears[y][col];
                    shown[at] = c == 'a' ? unchecked((int)0xff535a68) : c == 'b' ? unchecked((int)0xff3a3338) : c == 'c' ? unchecked((int)0xff6e7686) : c == 's' ? unchecked((int)0xff929bad) : 0x01000000; // the gap between can be clicked too
                }
        }
        if (arrow > 0)
        {
            int cut = arrow >= 1 ? 0 : arrow > .5 ? 2 : 3;
            for (int y = cut; y < 9 - cut; y++) for (int x = cut; x < 9 - cut; x++)
                {
                    char c = cut == 0 ? Button[y][x] : x == cut || y == cut || x == 8 - cut || y == 8 - cut ? 'e' : 'p'; if (c == '.') continue;
                    if (onButton && cut == 0) c = c == '#' ? 'p' : c == 'p' || c == 's' ? '#' : c;
                    shown[(ButtonY + y) * W + ButtonX + x] = unchecked((int)(c == 'e' ? 0xff333642 : c == 'p' ? 0xfffff6e0 : c == 's' ? 0xffecdcb8 : 0xffc96f4a));
                }
        }
    }

    bool dissolving; double blendFor = 1.2, moment; // moment: when the picture is of; both places must show the same one
    void Draw()
    {
        scene.DrawTo(picture);
        double p = (Now - changedAt) / blendFor;
        dissolving = p < 1; if (!dissolving) leaving = null;
        if (leaving != null) { leaving.MoveTo(moment); leaving.DrawTo(last); }
        if (dissolving)
            for (int i = 0; i < ClipFile.W * ClipFile.H; i++)
                if ((uint)(i * 2654435761u) / 4294967296.0 > p) Buffer.BlockCopy(last, i * 4, picture, i * 4, 4);
        Compose();
        for (int y = 0; y < ClipFile.H; y++)
        {
            int row = y * block * width;
            for (int x = 0; x < ClipFile.W; x++)
            {
                int colour = shown[y * ClipFile.W + x];
                for (int k = 0; k < block; k++) screenPixels[row + x * block + k] = colour;
            }
            for (int k = 1; k < block; k++) Buffer.BlockCopy(screenPixels, row * 4, screenPixels, (row + k * width) * 4, width * 4);
        }
        Marshal.Copy(screenPixels, 0, bits, screenPixels.Length);
        var pos = new Native.POINT { x = Left, y = Top };
        var dim = new Native.POINT { x = width, y = height };
        var zero = new Native.POINT();
        var blend = new Native.BLEND { op = 0, flags = 0, alpha = (byte)(from == null ? 255 : 0), format = 1 };
        Native.UpdateLayeredWindow(Handle, IntPtr.Zero, ref pos, ref dim, memDc, ref zero, 0, ref blend, 2);
    }

    void FreeBitmap()
    {
        if (memDc == IntPtr.Zero) return;
        Native.SelectObject(memDc, oldBitmap); Native.DeleteObject(dib); Native.DeleteDC(memDc);
        memDc = IntPtr.Zero;
    }

    // ---------------------------------------------------------------- place on the taskbar
    void Place()
    {
        if (scene == null) return;
        if (centreX == int.MinValue)
        {
            var a = Screen.PrimaryScreen.WorkingArea;
            centreX = a.Right - width / 2 - 24;
            screenName = Screen.PrimaryScreen.DeviceName; // monitors can overlap sideways, so name the one we mean
        }
        Screen best = null; int bestGap = int.MaxValue;
        foreach (var s in Screen.AllScreens)
        {
            int gap = centreX < s.Bounds.Left ? s.Bounds.Left - centreX : centreX >= s.Bounds.Right ? centreX - s.Bounds.Right + 1 : 0;
            if (screenName == s.DeviceName) gap = gap == 0 ? -1 : gap;
            if (gap < bestGap) { bestGap = gap; best = s; }
        }
        PlaceOn(best);
    }

    string screenName = "";
    void PlaceOn(Screen s)
    {
        screenName = s.DeviceName;
        var a = s.WorkingArea;
        int x = Math.Max(a.Left, Math.Min(a.Right - width, centreX - width / 2));
        SetBounds(x, a.Bottom - height, width, height); if (bubble != null) bubble.Sit(Bounds, a);
    }

    void OnDisplayChanged(object o, EventArgs e) { BeginInvoke((Action)Place); }
    void OnPreferenceChanged(object o, UserPreferenceChangedEventArgs e) { if (e.Category == UserPreferenceCategory.Desktop) BeginInvoke((Action)Place); }

    // ---------------------------------------------------------------- new versions
    bool autoUpdate = true, looking, dialog; string skip = ""; // skip: a version that didn't start here
    volatile string found; DateTime nextLook = DateTime.UtcNow.AddMinutes(1);

    // just started by the version before: once he is drawn, in the right weather, take his place
    bool drawnRight, saidReady; string original; int tidied;
    void TakeOver()
    {
        if (from == null) return;
        if (from.Forgotten || (Program.Claim() && !from.MayShow)) { from = null; Close(); return; } // or the old one was closed meanwhile, so he is not wanted
        if (!saidReady)
        {
            bool waiting = weatherOn && city != null && report == null && !failed;
            if (clock.Elapsed.TotalSeconds < (waiting ? 15 : 3)) return;
            if (!drawnRight) { scene = null; dissolving = false; ChooseScene(); Draw(); drawnRight = true; return; } // straight into the weather, with no change to watch
            from.SayReady(); saidReady = true; return;
        }
        if (!from.MayShow) return;
        LoadSettings(); SetSize(size); var h = from; from = null; PassClicks(); CheckFullscreen(); Draw(); h.SayShown(); original = h.Original;
        tray.Visible = true; nextLook = DateTime.UtcNow.AddDays(1);
        if (Dates.Birthday == 0) BeginInvoke((Action)SetBirthday);
    }

    // once he is here to stay: not before he is welcomed, or while he is moving
    bool listed;
    void Listed() { if (listed || from != null || to != null || Dates.Birthday == 0 || !Program.Claim()) return; listed = true; try { Setup.List(); } catch { } }

    // look a minute after starting and then once a day; an hour after a failure
    void KeepNew()
    {
        if (from != null) return;
        if (to != null)
        {
            if (to.Moving)
            {
                if (to.Ready && Calm() && to.Finish()) { MovedIn(); Close(); }
                else if (to.Failed || (to.Ready && Calm())) { to.Undo(); to = null; StayPut(); if (startAfter && !Setup.Exposed) try { Setup.Start(Updates.Exe, true); } catch { } ChooseScene(); SaveSettings(); }
                return;
            }
            if (to.Failed) { bool fine = to.GaveUp; string v = to.Undo(); to = null; if (fine) nextLook = DateTime.UtcNow.AddHours(1); else skip = v; SaveSettings(); }
            else if (to.Ready && Calm()) { if (to.Finish()) Close(); else { skip = to.Undo(); to = null; SaveSettings(); } }
            return;
        }
        if (nextLook > DateTime.UtcNow.AddDays(1.1)) nextLook = DateTime.UtcNow; // the computer's clock was put right
        if (found != null)
        {
            if (!Calm()) return;
            var h = Passing();
            string v = found; found = null;
            try { h.Start(v); to = h; }
            catch (InvalidOperationException) { skip = v; SaveSettings(); }
            catch { Updates.Clear(); nextLook = DateTime.UtcNow.AddHours(1); } // a file was busy
        }
        else if (autoUpdate && !looking && DateTime.UtcNow >= nextLook) Look(false);
    }
    bool Calm()
    {
        if ((hiddenForFullscreen && (to == null || !to.Moving)) || pressed || menu.Visible || dialog || askingBirthday || scene == null || Dates.StayUp(Dates.Clock())) return false;
        return down ? sunk >= 1 : sunk == 0 && leaving == null && !dissolving && !scene.Occupied && !scene.Turning;
    }

    void Look(bool asked) // asked: someone chose it from the menu, so tell them how it went
    {
        if (looking || to != null) return;
        looking = true; string except = asked ? null : skip;
        ThreadPool.QueueUserWorkItem(delegate
        {
            string v = null, say; bool ok = false;
            try { v = Updates.Fetch(except); ok = true; if (v != null && !asked && !autoUpdate) { Updates.Clear(); v = null; } // turned off meanwhile
                say = v == null ? "He's up to date: version " + Updates.Version + "." : "Found version " + v + ". He'll switch to it in a moment."; }
            catch (UnauthorizedAccessException) { say = "He can't update himself in this folder. Move him to a folder of your own, such as Documents."; }
            catch (InvalidDataException) { say = "The update didn't pass its safety check, so he left it alone."; }
            catch { say = "Couldn't look for a new version. He'll try again later."; }
            nextLook = DateTime.UtcNow.AddHours(ok ? 24 : 1); if (v != null) found = v; looking = false;
            if (asked) try { BeginInvoke((Action)(() => tray.ShowBalloonTip(6000, "KonaWidget", say, ToolTipIcon.None))); } catch (InvalidOperationException) { }
        });
    }

    // how far he leans while he is being moved: a spring, so he lags behind when he is pulled along and tips the other way when it stops
    double lean, leaning, pulled, rode; int leftWas, leans;
    bool Ride(double now)
    {
        double dt = Math.Min(.1, now - rode); rode = now;
        if (!dragging) { lean = leaning = pulled = 0; leans = 0; leftWas = Left; return scene.Hold(false, 0, now); }
        if (dt > 0)
        {
            pulled += ((Left - leftWas) / (double)block / dt - pulled) * Math.Min(1, dt / .05); leftWas = Left; // blocks a second
            leaning += (170 * (Math.Max(-2, Math.Min(2, -pulled / 40)) - lean) - 5 * leaning) * dt; lean += leaning * dt;
            if (Math.Abs(lean - leans) > .6) leans = Math.Max(-2, Math.Min(2, (int)Math.Round(lean)));
        }
        return scene.Hold(true, leans, now);
    }

    // a click plays the reaction of whatever is under the pointer; press and move to drag him along the taskbar
    protected override void OnMouseDown(MouseEventArgs e)
    {
        if (e.Button == MouseButtons.Left) { pressed = true; dragging = false; pressedAt = e.Location; dragOffset = e.X - width / 2; Capture = true; }
    }
    protected override void OnMouseMove(MouseEventArgs e)
    {
        if (!pressed) return;
        if (!dragging && Math.Abs(e.X - pressedAt.X) <= SystemInformation.DragSize.Width && Math.Abs(e.Y - pressedAt.Y) <= SystemInformation.DragSize.Height) return;
        dragging = true;
        var c = Cursor.Position;
        centreX = c.X - dragOffset;
        PlaceOn(Screen.FromPoint(c));
        Draw();
    }
    protected override void OnMouseCaptureChanged(EventArgs e) // something else took the mouse away: he is put down where he is
    {
        base.OnMouseCaptureChanged(e); if (!pressed || Capture) return;
        pressed = false; if (dragging) { dragging = false; centreX = Left + width / 2; SaveSettings(); }
    }
    protected override void OnMouseUp(MouseEventArgs e)
    {
        if (e.Button == MouseButtons.Left && pressed)
        {
            pressed = false; Capture = false;
            if (dragging) { dragging = false; centreX = Left + width / 2; SaveSettings(); }
            else if (down) Rise();
            else if (arrow > 0 && OnButton(pressedAt.X / block, pressedAt.Y / block)) Duck();
            else if (sunk == 0) React(pressedAt.X, pressedAt.Y);
        }
        if (e.Button == MouseButtons.Right) ShowMenu(Cursor.Position.X);
    }

    void React(int x, int y)
    {
        scene.React(scene.At(x / block, y / block), Now);
        Advance();
    }

    // get out of the way of games and full-screen video on the same monitor
    void CheckFullscreen()
    {
        bool full = false;
        IntPtr f = Native.GetForegroundWindow();
        if (f != IntPtr.Zero && f != Handle)
        {
            var name = new StringBuilder(64); Native.GetClassName(f, name, 64);
            string n = name.ToString();
            Native.RECT r;
            if (n != "Progman" && n != "WorkerW" && !n.StartsWith("Shell_") && !n.StartsWith("Windows.UI.Core") && !n.StartsWith("XamlExplorer") && Native.GetWindowRect(f, out r))
            {
                var b = Screen.FromHandle(Handle).Bounds;
                full = r.l <= b.Left && r.t <= b.Top && r.r >= b.Right && r.b >= b.Bottom;
            }
        }
        if (full == hiddenForFullscreen) return;
        hiddenForFullscreen = full; if (bubble != null) bubble.Visible = !full && !down;
        // hide / show without activating; when coming back, return to the top
        Native.SetWindowPos(Handle, new IntPtr(-1), 0, 0, 0, 0, 0x1 | 0x2 | 0x10 | (full ? 0x80u : 0x40u));
    }

    // ---------------------------------------------------------------- menu + settings
    // over the top of him, or of his ears while he hides, so he is never covered up; near the mouse, and all of it on his screen
    void ShowMenu(int x)
    {
        int first = 0; while (first < shown.Length && ((uint)shown[first] >> 24) == 0) first++;
        var a = Screen.FromHandle(Handle).WorkingArea; int top = Top + (first < shown.Length ? first / ClipFile.W : 0) * block - block;
        AboveMenu.Floor = top; var need = menu.GetPreferredSize(Size.Empty);
        x = Math.Max(Left, Math.Min(Right - need.Width, x - need.Width / 2)); if (need.Width > Width) x = Left + (Width - need.Width) / 2;
        menu.Show(new Point(Math.Max(a.Left, Math.Min(a.Right - need.Width, x)), Math.Max(a.Top, top - need.Height)));
    }

    void BuildMenu()
    {
        var hide = new ToolStripMenuItem("Hide him", null, delegate { if (down) Rise(); else Duck(); });
        menu.Items.Add(hide); menu.Items.Add(new ToolStripSeparator());
        var scenes = new AboveItem("Scene");
        var auto = new ToolStripMenuItem("Change with the date", null, delegate { Pin(null); });
        scenes.DropDownItems.Add(auto);
        scenes.DropDownItems.Add(new ToolStripSeparator());
        var spots = new List<ToolStripMenuItem>();
        foreach (var season in new[] { "Winter", "Spring", "Summer", "Autumn", "" })
        {
            var into = scenes;
            if (season == "") scenes.DropDownItems.Add(new ToolStripSeparator());
            else scenes.DropDownItems.Add(into = new AboveItem(season));
            foreach (var s in Scene.All)
            {
                if (s[3] != season.ToLowerInvariant()) continue;
                string key = s[0]; var it = new ToolStripMenuItem(s[1], null, delegate { Pin(key); }) { Tag = key };
                into.DropDownItems.Add(it); spots.Add(it);
            }
        }
        menu.Items.Add(scenes);

        var how = new AboveItem("Pose");
        var himself = new ToolStripMenuItem("Let him decide", null, delegate { tryPose = null; Rise(); ChoosePose(); });
        how.DropDownItems.Add(himself); how.DropDownItems.Add(new ToolStripSeparator());
        foreach (var w in Habits.Poses) { string key = w[0]; how.DropDownItems.Add(new ToolStripMenuItem(w[1], null, delegate { tryPose = tryPose == key ? null : key; Rise(); ChoosePose(); }) { Tag = key }); }
        menu.Items.Add(how);

        var weather = new AboveItem("Weather");
        var status = new ToolStripMenuItem { Enabled = false };
        var match = new ToolStripMenuItem("Match my weather", null, delegate
        {
            if (city == null) { tryWeather = null; SetCity(); return; }
            weatherOn = tryWeather != null || !weatherOn; tryWeather = null; nextAsk = DateTime.MinValue;
            if (!weatherOn) report = null;
            AskWeather(); ChooseScene(true); SaveSettings();
        });
        weather.DropDownItems.Add(status); weather.DropDownItems.Add(match);
        weather.DropDownItems.Add(new ToolStripMenuItem("Set my city...", null, delegate { SetCity(); }));
        weather.DropDownItems.Add(new ToolStripSeparator());
        weather.DropDownItems.Add(new ToolStripMenuItem("Or pretend it's:") { Enabled = false });
        foreach (var w in Weathers) { string key = w[0]; weather.DropDownItems.Add(new ToolStripMenuItem(w[1], null, delegate { tryWeather = tryWeather == key ? null : key; Play(); ChooseScene(true); }) { Tag = key }); }
        menu.Items.Add(weather);

        var times = new AboveItem("Time of day");
        var real = new ToolStripMenuItem("Match the real time", null, delegate { tryTime = null; ChooseScene(true); });
        var moon = new ToolStripMenuItem { Enabled = false };
        times.DropDownItems.Add(moon); times.DropDownItems.Add(real); times.DropDownItems.Add(new ToolStripSeparator());
        foreach (var w in new[] { "Dawn", "Morning", "Noon", "Dusk", "Night" }) { string key = w.ToLowerInvariant(); times.DropDownItems.Add(new ToolStripMenuItem(w, null, delegate { tryTime = tryTime == key ? null : key; ChooseScene(true); }) { Tag = key }); }
        menu.Items.Add(times);
        var birthday = new ToolStripMenuItem("Your birthday...", null, delegate { SetBirthday(); });
        menu.Items.Add(birthday);
        menu.Items.Add(new ToolStripSeparator());
        for (int i = 0; i < Sizes.Length; i++)
        {
            int s = Sizes[i];
            menu.Items.Add(new ToolStripMenuItem(Names[i], null, delegate { SetSize(s); SaveSettings(); }) { Tag = s });
        }
        menu.Items.Add(new ToolStripSeparator());
        var through = new ToolStripMenuItem("Let clicks pass through him");
        through.Click += delegate
        {
            clickThrough = !clickThrough; PassClicks(); SaveSettings();
        };
        var startup = new ToolStripMenuItem("Start with Windows");
        startup.Click += delegate
        {
            bool on = !Setup.Starts(Updates.Exe);
            if (on && Setup.Exposed)
            {
                if (to != null) return;
                dialog = true; var answer = MessageBox.Show("To start with Windows he needs a folder of his own. Websites can leave files where he is now, and that isn't safe.\n\nMove him there?", "KonaWidget", MessageBoxButtons.OKCancel, MessageBoxIcon.Question); dialog = false;
                if (answer == DialogResult.OK) { startAfter = true; MoveIn(); }
                return;
            }
            Setup.Start(Updates.Exe, on);
        };
        menu.Items.Add(through);
        menu.Items.Add(startup);
        var updates = new AboveItem("Updates");
        var news = new ToolStripMenuItem("What's new", null, delegate { Rise(); ShowNews(News.Latest()); });
        var itself = new ToolStripMenuItem("Update automatically", null, delegate { autoUpdate = !autoUpdate; if (!autoUpdate && found != null) { found = null; Updates.Clear(); } nextLook = DateTime.UtcNow; SaveSettings(); });
        var check = new ToolStripMenuItem("Check for updates now", null, delegate { Look(true); });
        updates.DropDownItems.Add(new ToolStripMenuItem("Version " + Updates.Version) { Enabled = false }); updates.DropDownItems.Add(news); updates.DropDownItems.Add(check); updates.DropDownItems.Add(itself);
        menu.Items.Add(updates);
        menu.Items.Add(new ToolStripSeparator());
        menu.Items.Add(new ToolStripMenuItem("Quit", null, delegate { Close(); }));
        menu.Opening += delegate
        {
            foreach (ToolStripItem it in menu.Items) if (it.Tag != null) ((ToolStripMenuItem)it).Checked = it.Tag.Equals(size);
            foreach (var it in spots) it.Checked = it.Tag.Equals(pinned);
            foreach (ToolStripItem it in weather.DropDownItems) if (it.Tag != null) ((ToolStripMenuItem)it).Checked = it.Tag.Equals(tryWeather);
            foreach (ToolStripItem it in times.DropDownItems) if (it.Tag != null) ((ToolStripMenuItem)it).Checked = it.Tag.Equals(tryTime);
            foreach (ToolStripItem it in how.DropDownItems) if (it.Tag != null) ((ToolStripMenuItem)it).Checked = it.Tag.Equals(tryPose);
            himself.Checked = tryPose == null;
            match.Checked = weatherOn && city != null && tryWeather == null; real.Checked = tryTime == null;
            status.Text = WeatherText();
            moon.Text = "Tonight: " + Dates.MoonName(Dates.Moon(DateTime.UtcNow)) + (Dates.Shower(Dates.Clock().Date.AddHours(20)) ? ", and shooting stars" : "");
            auto.Checked = pinned == null;
            birthday.Text = Dates.Birthday == 0 ? "Your birthday..." : "Your birthday: " + Dates.BirthdayText + "...";
            hide.Text = down ? "Bring him back" : "Hide him";
            scenes.Text = "Scene: " + scene.Title;
            through.Checked = clickThrough;
            startup.Checked = Setup.Starts(Updates.Exe);
            itself.Checked = autoUpdate; check.Enabled = !looking && to == null && found == null;
        };
    }

    static readonly string[][] Weathers = { new[] { "clear", "Clear" }, new[] { "cloudy", "Cloudy" }, new[] { "rain", "Rain" }, new[] { "storm", "Thunderstorm" }, new[] { "snow", "Snow" }, new[] { "fog", "Fog" }, new[] { "wind", "Windy" } };

    string WeatherText()
    {
        if (city == null) return "No city set yet";
        string where = city.Name.Split(',')[0]; var r = report;
        if (!weatherOn) return "Weather is off";
        if (r == null) return failed ? "Couldn't get the weather for " + where + "; trying again soon" : "Getting the weather for " + where + "...";
        string temp = RegionInfo.CurrentRegion.IsMetric ? Math.Round(r.TempC) + "\u00B0C" : Math.Round(r.TempC * 9 / 5 + 32) + "\u00B0F";
        return Array.Find(Weathers, w => w[0] == r.Kind)[1] + ", " + temp + " in " + where + (r.SnowCm >= .5 ? ", snow on the ground" : "");
    }

    void SetCity()
    {
        using (var box = new CityBox(Icon))
        {
            dialog = true; var answer = box.ShowDialog(); dialog = false;
            if (answer != DialogResult.OK || box.Chosen == null) return;
            city = box.Chosen;
        }
        weatherOn = true; tryWeather = null; report = null; failed = false; nextAsk = DateTime.MinValue;
        AskWeather(); ChooseScene(); SaveSettings();
    }

    // into a folder of his own, the way one version hands over to the next: he is never off the screen
    bool startAfter; string lived;
    bool MoveIn()
    {
        try
        {
            Setup.MoveIn(); lived = settingsPath; settingsPath = Setup.Settings; SaveSettings(); if (!File.Exists(settingsPath)) throw new IOException();
            var h = Passing(); h.Move(); to = h; return true;
        }
        catch { Setup.MoveOut(); StayPut(); return false; }
    }
    void StayPut() { if (lived != null) settingsPath = lived; lived = null; tray.ShowBalloonTip(6000, "KonaWidget", "He couldn't move into his own folder, so he'll stay in this one.", ToolTipIcon.None); }
    void MovedIn()
    {
        try { Setup.AddLink(); } catch { }
        if (startAfter) try { Setup.Start(Setup.Exe, true); } catch { }
        if (loaded) try { File.Delete(lived); } catch { }
    }
    Handover Passing() { return new Handover { Began = DateTime.UtcNow.AddSeconds(-Now), Pose = pose, NextPose = nextPose, TryPose = tryPose, TryWeather = tryWeather, TryTime = tryTime, Snow = playSnow, Wet = playWet, Ears = down ? earsAt : -1 }; }

    // what's new since the last version whose news was read
    string seen = Updates.Version; Bubble bubble;
    void TellNews()
    {
        if (seen == Updates.Version || bubble != null || from != null || to != null || askingBirthday || dialog || hiddenForFullscreen || sunk > 0 || clock.Elapsed.TotalSeconds < 4 || Dates.StayUp(Dates.Clock())) return;
        var news = News.Since(seen); if (news.Count == 0) { seen = Updates.Version; SaveSettings(); return; }
        ShowNews(news);
    }
    void ShowNews(List<string> news)
    {
        if (bubble != null || news.Count == 0) return;
        bubble = new Bubble("What's new", news, block, Native.Dpi(Handle)); bubble.Sit(Bounds, Screen.FromHandle(Handle).WorkingArea);
        bubble.FormClosed += delegate { bubble = null; if (!Disposing && !IsDisposed && !quitting) { seen = Updates.Version; SaveSettings(); } }; bubble.Show();
    }
    bool quitting;

    bool askingBirthday;
    void SetBirthday()
    {
        if (askingBirthday) return;
        askingBirthday = true; bool isNew = Dates.Birthday == 0;
        using (var box = new BirthdayBox(Icon, Dates.Birthday, isNew, isNew && Setup.Homeless))
            if (box.ShowDialog() == DialogResult.OK && box.Chosen != 0)
            {
                Dates.Birthday = box.Chosen; if (isNew) startAfter = box.Startup;
                if (!isNew || !box.OwnFolder || !MoveIn()) { if (isNew && startAfter && !Setup.Exposed) try { Setup.Start(Updates.Exe, true); } catch { } ChooseScene(); SaveSettings(); }
            }
        askingBirthday = false;
    }

    void Pin(string key)
    {
        if (key == null) tryPose = null;
        if (key == null || !Scene.Everyday(key)) tryWeather = tryTime = null; // holidays have no weather to try
        Rise(); pinned = key; ChooseScene(); Draw(); SaveSettings();
    }

    void PassClicks()
    {
        int ex = Native.GetWindowLong(Handle, -20);
        Native.SetWindowLong(Handle, -20, clickThrough && !down ? ex | 0x20 : ex & ~0x20); // his ears can always be clicked
    }

    // is this a settings.txt of his? In a folder like Downloads it may well be another program's
    public static bool His(string file)
    {
        try { int s; if (new FileInfo(file).Length > 4096) return false; var p = File.ReadAllText(file).Split('|'); return p.Length > 3 && int.TryParse(p[0], out s) && Array.IndexOf(Sizes, s) >= 0; } catch { return false; }
    }

    void LoadSettings()
    {
        try
        {
            if (!His(settingsPath) && File.Exists(settingsPath)) settingsPath = Path.Combine(Path.GetDirectoryName(settingsPath), "KonaWidget settings.txt"); // that one belongs to something else, so leave it be
            var p = File.ReadAllText(settingsPath).Split('|');
            size = int.Parse(p[0]);
            centreX = int.Parse(p[1]); clickThrough = p[2] == "1"; screenName = p[3];
            if (p.Length > 4 && Scene.Exists(p[4].Trim())) pinned = p[4].Trim();
            if (p.Length > 8)
            {
                weatherOn = p[5] == "1";
                if (p[8].Trim() != "") city = new Place { Lat = double.Parse(p[6], CultureInfo.InvariantCulture), Lon = double.Parse(p[7], CultureInfo.InvariantCulture), Name = p[8].Trim() };
            }
            int b; if (p.Length > 9 && int.TryParse(p[9], out b) && b / 100 >= 1 && b / 100 <= 12 && b % 100 >= 1 && b % 100 <= DateTime.DaysInMonth(2024, b / 100)) Dates.Birthday = b;
            if (p.Length > 10) autoUpdate = p[10].Trim() != "0";
            if (p.Length > 11) skip = p[11].Trim();
            seen = p.Length > 12 ? p[12].Trim() : "1.0.0"; loaded = true;
        }
        catch { } // first run, or an unreadable file: keep the defaults
    }

    bool loaded;
    void SaveSettings()
    {
        if (Dates.Birthday == 0) return; // he hasn't been welcomed yet, and this may be someone's Downloads folder
        try { File.WriteAllText(settingsPath, size + "|" + centreX + "|" + (clickThrough ? "1" : "0") + "|" + screenName + "|" + (pinned ?? "auto")
            + "|" + (weatherOn ? "1" : "0") + "|" + (city == null ? "||" : city.Lat.ToString("0.0", CultureInfo.InvariantCulture) + "|" + city.Lon.ToString("0.0", CultureInfo.InvariantCulture) + "|" + city.Name) + "|" + Dates.Birthday.ToString("0000", CultureInfo.InvariantCulture) + "|" + (autoUpdate ? "1" : "0") + "|" + skip + "|" + seen); }
        catch { }
    }

    protected override void OnFormClosed(FormClosedEventArgs e)
    {
        SystemEvents.DisplaySettingsChanged -= OnDisplayChanged;
        SystemEvents.UserPreferenceChanged -= OnPreferenceChanged;
        tick.Stop(); watch.Stop(); quitting = true; if (bubble != null) bubble.Close();
        tray.Visible = false; tray.Dispose();
        FreeBitmap();
        base.OnFormClosed(e);
    }
}

static class Native
{
    [ComImport, Guid("00021401-0000-0000-C000-000000000046")] public class ShellLink { }
    [ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("000214F9-0000-0000-C000-000000000046")]
    public interface IShellLink
    {
        void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder file, int max, IntPtr found, int flags); void GetIDList(out IntPtr list); void SetIDList(IntPtr list);
        void GetDescription([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder name, int max); void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string name);
        void GetWorkingDirectory([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder dir, int max); void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string dir);
        void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder args, int max); void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string args);
        void GetHotkey(out short key); void SetHotkey(short key); void GetShowCmd(out int show); void SetShowCmd(int show);
        void GetIconLocation([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder path, int max, out int icon); void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string path, int icon);
        void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string path, int reserved); void Resolve(IntPtr window, int flags); void SetPath([MarshalAs(UnmanagedType.LPWStr)] string file);
    }
    [DllImport("advapi32.dll", SetLastError = true)] static extern bool GetTokenInformation(IntPtr token, int which, out int value, int size, out int needed);
    public static bool Elevated() // started with "Run as administrator" by someone who normally isn't; where Windows makes no difference, neither does he
    {
        try { int kind, n; using (var me = System.Security.Principal.WindowsIdentity.GetCurrent()) return GetTokenInformation(me.Token, 18, out kind, 4, out n) && kind == 2; } catch { return false; }
    }
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern IntPtr FindWindowEx(IntPtr inside, IntPtr after, string kind, string title);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr window, out int process);
    [DllImport("user32.dll")] static extern bool PostMessage(IntPtr window, int message, IntPtr w, IntPtr l);
    public static void AskToClose(int process, string title)
    {
        int whose; for (var w = FindWindowEx(IntPtr.Zero, IntPtr.Zero, null, title); w != IntPtr.Zero; w = FindWindowEx(IntPtr.Zero, w, null, title)) { GetWindowThreadProcessId(w, out whose); if (whose == process) PostMessage(w, 0x10, IntPtr.Zero, IntPtr.Zero); }
    }
    [DllImport("kernel32.dll")] public static extern bool SetDefaultDllDirectories(uint which);
    [DllImport("user32.dll")] static extern uint GetDpiForWindow(IntPtr h);
    public static float Dpi(IntPtr h) { try { uint d = GetDpiForWindow(h); return d == 0 ? 96 : d; } catch (EntryPointNotFoundException) { return 96; } }
    [StructLayout(LayoutKind.Sequential)] public struct POINT { public int x, y; }
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int l, t, r, b; }
    [StructLayout(LayoutKind.Sequential, Pack = 1)] public struct BLEND { public byte op, flags, alpha, format; }
    [StructLayout(LayoutKind.Sequential)] public struct BITMAPINFO { public int size, width, height; public short planes, bitCount; public int compression, imageSize, xppm, yppm, used, important, colours; }
    [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr v);
    [DllImport("user32.dll", SetLastError = true)] public static extern bool UpdateLayeredWindow(IntPtr h, IntPtr dst, ref POINT pos, ref POINT size, IntPtr src, ref POINT srcPos, int key, ref BLEND b, int flags);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int w, int hh, uint flags);
    [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr h, int i);
    [DllImport("user32.dll")] public static extern int SetWindowLong(IntPtr h, int i, int v);
    [DllImport("gdi32.dll")] public static extern IntPtr CreateCompatibleDC(IntPtr h);
    [DllImport("gdi32.dll")] public static extern IntPtr CreateDIBSection(IntPtr h, ref BITMAPINFO bi, uint usage, out IntPtr bits, IntPtr section, uint offset);
    [DllImport("gdi32.dll")] public static extern IntPtr SelectObject(IntPtr h, IntPtr o);
    [DllImport("gdi32.dll")] public static extern bool DeleteObject(IntPtr o);
    [DllImport("gdi32.dll")] public static extern bool DeleteDC(IntPtr h);
}
