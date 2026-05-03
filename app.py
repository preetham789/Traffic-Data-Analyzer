import re
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from database import DatabaseManager
from dataset_utils import calculate_metrics, create_sample_dataset, load_traffic_csv


APP_TITLE = "Traffic Data Analyzer"
PRIMARY = "#0b6b5a"
PRIMARY_DARK = "#073b3a"
ACCENT = "#ffbf47"
BLUE = "#2f80ed"
ROSE = "#e05263"
BG = "#eef3f6"
PANEL = "#ffffff"
TEXT = "#1e293b"
MUTED = "#64748b"
LINE = "#d9e2e8"


class TrafficAnalyzerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1100x720")
        self.minsize(980, 640)
        self.configure(bg=BG)

        self.db = DatabaseManager()
        self.current_user = None
        self.current_df = None
        self.dataset_path = None
        self.chart_canvas = None
        self.chart_canvases = []

        self._setup_styles()
        self.show_loading()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 11))
        style.configure("Title.TLabel", background=BG, foreground=PRIMARY_DARK, font=("Segoe UI", 26, "bold"))
        style.configure("Hero.TLabel", background=PRIMARY_DARK, foreground="#ffffff", font=("Segoe UI", 26, "bold"))
        style.configure("HeroSub.TLabel", background=PRIMARY_DARK, foreground="#cfe8e2", font=("Segoe UI", 11))
        style.configure("PanelTitle.TLabel", background=PANEL, foreground=TEXT, font=("Segoe UI", 15, "bold"))
        style.configure("Small.TLabel", background=PANEL, foreground=MUTED, font=("Segoe UI", 9))
        style.configure("Metric.TLabel", background=PANEL, foreground=PRIMARY_DARK, font=("Segoe UI", 24, "bold"))
        style.configure("TEntry", font=("Segoe UI", 11), padding=9, relief="flat")
        style.configure("Primary.TButton", font=("Segoe UI", 11, "bold"), padding=11, background=PRIMARY, foreground="#ffffff")
        style.configure("Soft.TButton", font=("Segoe UI", 10), padding=10, background="#e7f2ef", foreground=PRIMARY_DARK)
        style.configure("Danger.TButton", font=("Segoe UI", 10, "bold"), padding=9, background="#fff1f2", foreground=ROSE)
        style.configure("TNotebook", background=PANEL, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=(18, 8), background="#edf4f2", foreground=PRIMARY_DARK)
        style.map("TNotebook.Tab", background=[("selected", PANEL)], foreground=[("selected", PRIMARY)])
        style.map("Primary.TButton", background=[("active", "#09564a")], foreground=[("active", "#ffffff")])
        style.map("Soft.TButton", background=[("active", "#d4ebe5")])
        style.map("Danger.TButton", background=[("active", "#ffe4e6")])
        style.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor="#dce7eb", bordercolor="#dce7eb")

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_loading(self):
        self.clear()
        frame = tk.Frame(self, bg=PRIMARY_DARK)
        frame.pack(expand=True, fill="both")
        emblem = tk.Canvas(frame, width=96, height=96, bg=PRIMARY_DARK, highlightthickness=0)
        emblem.pack(pady=(145, 18))
        emblem.create_oval(10, 10, 86, 86, fill=PRIMARY, outline="")
        emblem.create_line(48, 24, 48, 72, fill="#ffffff", width=7, capstyle="round")
        emblem.create_line(31, 44, 65, 44, fill=ACCENT, width=7, capstyle="round")
        ttk.Label(frame, text=APP_TITLE, style="Hero.TLabel").pack(pady=(0, 8))
        ttk.Label(frame, text="Preparing database, dataset, and analysis workspace", style="HeroSub.TLabel").pack()
        progress = ttk.Progressbar(frame, mode="indeterminate", length=360)
        progress.pack(pady=24)
        progress.start(12)
        self.after(1200, self.initialize_database)

    def initialize_database(self):
        if self.db.connect():
            create_sample_dataset()
            self.show_login()

    def auth_layout(self, heading):
        self.clear()
        outer = ttk.Frame(self, padding=0)
        outer.pack(expand=True, fill="both")

        hero = tk.Frame(outer, bg=PRIMARY_DARK, width=390)
        hero.pack(side="left", fill="both")
        hero.pack_propagate(False)
        tk.Label(hero, text="TRAFFIC\nFLOW", bg=PRIMARY_DARK, fg="#ffffff", font=("Segoe UI", 31, "bold"), justify="left").pack(anchor="w", padx=42, pady=(86, 8))
        tk.Label(
            hero,
            text="Analyze peak hours,\naverage volume,\nand weekly movement.",
            bg=PRIMARY_DARK,
            fg="#cfe8e2",
            font=("Segoe UI", 13),
            justify="left",
        ).pack(anchor="w", padx=44)
        strip = tk.Frame(hero, bg=ACCENT, height=7)
        strip.pack(fill="x", side="bottom")

        form_area = ttk.Frame(outer, padding=48)
        form_area.pack(side="left", expand=True, fill="both")
        ttk.Label(form_area, text=heading, style="Title.TLabel").pack(anchor="w", pady=(54, 8))
        ttk.Label(form_area, text="Use your registered credentials to continue.", foreground=MUTED).pack(anchor="w", pady=(0, 24))
        card = ttk.Frame(form_area, style="Panel.TFrame", padding=34)
        card.pack(anchor="w")
        return card

    def show_login(self):
        card = self.auth_layout("Login")

        username = self._field(card, "Username")
        password = self._field(card, "Password", show="*")

        def submit():
            user = username.get().strip()
            pwd = password.get().strip()
            if not user or not pwd:
                messagebox.showwarning("Validation", "Please enter username and password.")
                return
            result = self.db.login_user(user, pwd)
            if result:
                self.current_user = result
                self.show_dashboard()
            else:
                messagebox.showerror("Login Failed", "Invalid username or password.")

        ttk.Button(card, text="Login", style="Primary.TButton", command=submit).pack(fill="x", pady=(18, 8))
        ttk.Button(card, text="Create New Account", command=self.show_register).pack(fill="x")

    def show_register(self):
        card = self.auth_layout("Registration")

        full_name = self._field(card, "Full Name")
        email = self._field(card, "Email")
        username = self._field(card, "Username")
        password = self._field(card, "Password", show="*")
        confirm = self._field(card, "Confirm Password", show="*")

        def submit():
            name = full_name.get().strip()
            mail = email.get().strip()
            user = username.get().strip()
            pwd = password.get().strip()
            conf = confirm.get().strip()

            if not all([name, mail, user, pwd, conf]):
                messagebox.showwarning("Validation", "All fields are required.")
                return
            if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", mail):
                messagebox.showwarning("Validation", "Enter a valid email address.")
                return
            if len(user) < 4:
                messagebox.showwarning("Validation", "Username must be at least 4 characters.")
                return
            if len(pwd) < 6:
                messagebox.showwarning("Validation", "Password must be at least 6 characters.")
                return
            if pwd != conf:
                messagebox.showwarning("Validation", "Passwords do not match.")
                return

            ok, msg = self.db.register_user(name, user, pwd, mail)
            if ok:
                messagebox.showinfo("Success", msg)
                self.show_login()
            else:
                messagebox.showerror("Registration Failed", msg)

        ttk.Button(card, text="Register", style="Primary.TButton", command=submit).pack(fill="x", pady=(18, 8))
        ttk.Button(card, text="Back to Login", command=self.show_login).pack(fill="x")

    def _field(self, parent, label, show=None):
        ttk.Label(parent, text=label, background=PANEL, foreground=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(9, 3))
        entry = ttk.Entry(parent, width=42, show=show)
        entry.pack(fill="x", ipady=2)
        return entry

    def show_dashboard(self):
        self.clear()
        root = ttk.Frame(self, padding=0)
        root.pack(expand=True, fill="both")

        rail = tk.Frame(root, bg=PRIMARY_DARK, width=250)
        rail.pack(side="left", fill="y")
        rail.pack_propagate(False)
        tk.Label(rail, text="TDA", bg=PRIMARY_DARK, fg=ACCENT, font=("Segoe UI", 26, "bold")).pack(anchor="w", padx=26, pady=(28, 4))
        tk.Label(rail, text="Traffic Data Analyzer", bg=PRIMARY_DARK, fg="#e3f2ee", font=("Segoe UI", 10)).pack(anchor="w", padx=28)
        tk.Frame(rail, bg="#1c5551", height=1).pack(fill="x", padx=24, pady=24)
        tk.Label(rail, text="Dataset Tools", bg=PRIMARY_DARK, fg="#93c5bd", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=28, pady=(0, 8))
        ttk.Button(rail, text="Upload CSV Dataset", style="Primary.TButton", command=self.upload_dataset).pack(fill="x", padx=24, pady=4)
        ttk.Button(rail, text="Download CSV Dataset", style="Soft.TButton", command=self.download_dataset).pack(fill="x", padx=24, pady=4)

        self.file_label = tk.Label(
            rail,
            text="No dataset loaded",
            bg="#124946",
            fg="#e3f2ee",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=190,
            padx=14,
            pady=12,
        )
        self.file_label.pack(fill="x", padx=24, pady=(28, 18))

        tk.Label(rail, text="CSV FORMAT", bg=PRIMARY_DARK, fg="#93c5bd", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=28)
        tk.Label(
            rail,
            text="date, day, hour, location,\nvehicle_count, average_speed\n\nMinimum rows: 100",
            bg=PRIMARY_DARK,
            fg="#cfe8e2",
            font=("Segoe UI", 9),
            justify="left",
            wraplength=190,
        ).pack(anchor="w", padx=28, pady=(6, 0))
        ttk.Button(rail, text="Logout", style="Danger.TButton", command=self.show_login).pack(side="bottom", fill="x", padx=24, pady=24)

        workspace = ttk.Frame(root, padding=24)
        workspace.pack(side="left", expand=True, fill="both")

        header = ttk.Frame(workspace)
        header.pack(fill="x", pady=(0, 18))
        ttk.Label(header, text="Traffic Dashboard", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text=f"Welcome, {self.current_user['full_name']}  |  Live CSV analytics",
            foreground=MUTED,
        ).pack(anchor="w", pady=(2, 0))

        metrics = ttk.Frame(workspace)
        metrics.pack(fill="x")
        self.metric_labels = {}
        metric_colors = {
            "peak": PRIMARY,
            "average": BLUE,
            "total": ROSE,
        }
        for key, title, subtitle in [
            ("peak", "Peak Hour", "busiest road window"),
            ("average", "Average Count", "vehicles per record"),
            ("total", "Total Vehicles", "complete dataset"),
        ]:
            box = tk.Frame(metrics, bg=PANEL, highlightthickness=1, highlightbackground=LINE, padx=18, pady=16)
            box.pack(side="left", expand=True, fill="x", padx=(0, 14))
            tk.Frame(box, bg=metric_colors[key], width=42, height=4).pack(anchor="w", pady=(0, 10))
            ttk.Label(box, text=title, style="PanelTitle.TLabel").pack(anchor="w")
            ttk.Label(box, text=subtitle, style="Small.TLabel").pack(anchor="w")
            value = ttk.Label(box, text="-", style="Metric.TLabel")
            value.pack(anchor="w", pady=(8, 0))
            self.metric_labels[key] = value

        self.chart_frame = tk.Frame(workspace, bg=PANEL, highlightthickness=1, highlightbackground=LINE, padx=14, pady=14)
        self.chart_frame.pack(expand=True, fill="both", pady=(16, 0))
        ttk.Label(self.chart_frame, text="Upload or create a CSV dataset to view the line graph.", background=PANEL, foreground=MUTED).pack(expand=True)

        sample = Path("data/traffic_flow_sample.csv")
        if sample.exists():
            self.load_dataset(sample)

    def download_dataset(self):
        if self.current_df is None:
            messagebox.showwarning("No Dataset", "Please upload a CSV dataset first.")
            return

        default_name = self.dataset_path.name if self.dataset_path else "traffic_dataset.csv"
        target = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=default_name,
        )
        if target:
            self.current_df.to_csv(target, index=False)
            messagebox.showinfo("Downloaded", "CSV dataset saved successfully.")

    def upload_dataset(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if path:
            self.load_dataset(Path(path))

    def load_dataset(self, path):
        try:
            df = load_traffic_csv(path)
        except Exception as exc:
            messagebox.showerror("Dataset Error", str(exc))
            return

        self.current_df = df
        self.dataset_path = path
        self.file_label.configure(text=f"Loaded\n{path.name}\n\nRows: {len(df)}")
        self.db.save_dataset_upload(self.current_user["username"], path.name, len(df))
        self.update_analysis()

    def update_analysis(self):
        metrics = calculate_metrics(self.current_df)
        self.metric_labels["peak"].configure(text=f"{metrics['peak_hour']:02d}:00 ({metrics['peak_count']})")
        self.metric_labels["average"].configure(text=str(metrics["average_count"]))
        self.metric_labels["total"].configure(text=str(metrics["total_count"]))
        self.draw_chart(metrics)

    def draw_chart(self, metrics):
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
        self.chart_canvases = []

        notebook = ttk.Notebook(self.chart_frame)
        notebook.pack(expand=True, fill="both")

        overview_tab = ttk.Frame(notebook, style="Panel.TFrame")
        compare_tab = ttk.Frame(notebook, style="Panel.TFrame")
        insight_tab = ttk.Frame(notebook, style="Panel.TFrame")
        notebook.add(overview_tab, text="Flow Trends")
        notebook.add(compare_tab, text="Comparisons")
        notebook.add(insight_tab, text="Insights")

        self._draw_overview_charts(overview_tab, metrics)
        self._draw_comparison_charts(compare_tab, metrics)
        self._draw_insight_charts(insight_tab, metrics)

    def _prepare_axes(self, axes):
        for ax in axes:
            ax.set_facecolor("#fbfdfe")
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color(LINE)
            ax.spines["bottom"].set_color(LINE)
            ax.tick_params(colors=MUTED, labelsize=8)
            ax.title.set_color(TEXT)
            ax.xaxis.label.set_color(TEXT)
            ax.yaxis.label.set_color(TEXT)

    def _place_figure(self, parent, fig):
        fig.tight_layout(pad=2)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(expand=True, fill="both")
        self.chart_canvases.append(canvas)

    def _draw_overview_charts(self, parent, metrics):
        fig = Figure(figsize=(8, 4.8), dpi=100, facecolor=PANEL)
        hourly_ax = fig.add_subplot(211)
        weekly_ax = fig.add_subplot(212)
        self._prepare_axes([hourly_ax, weekly_ax])

        hourly = metrics["hourly"]
        weekly = metrics["weekly"]
        hourly_ax.plot(hourly["hour"], hourly["vehicle_count"], marker="o", color=PRIMARY, linewidth=2)
        hourly_ax.fill_between(hourly["hour"], hourly["vehicle_count"], color=PRIMARY, alpha=0.08)
        hourly_ax.set_title("Hourly Traffic Flow", color=TEXT, fontweight="bold")
        hourly_ax.set_xlabel("Hour")
        hourly_ax.set_ylabel("Vehicles")
        hourly_ax.grid(True, color=LINE, alpha=0.75)

        weekly_ax.plot(weekly["week"], weekly["vehicle_count"], marker="s", color=ACCENT, linewidth=2)
        weekly_ax.fill_between(weekly["week"], weekly["vehicle_count"], color=ACCENT, alpha=0.12)
        weekly_ax.set_title("Weekly Comparison", color=TEXT, fontweight="bold")
        weekly_ax.set_xlabel("Week Number")
        weekly_ax.set_ylabel("Vehicles")
        weekly_ax.grid(True, color=LINE, alpha=0.75)

        self._place_figure(parent, fig)

    def _draw_comparison_charts(self, parent, metrics):
        fig = Figure(figsize=(8, 4.8), dpi=100, facecolor=PANEL)
        daily_ax = fig.add_subplot(211)
        location_ax = fig.add_subplot(212)
        self._prepare_axes([daily_ax, location_ax])

        daily = metrics["daily"]
        location = metrics["location"].head(8)
        daily_ax.bar(daily["day"].astype(str), daily["vehicle_count"], color=BLUE, alpha=0.82)
        daily_ax.set_title("Day-wise Vehicle Count", fontweight="bold")
        daily_ax.set_xlabel("Day")
        daily_ax.set_ylabel("Vehicles")
        daily_ax.tick_params(axis="x", rotation=18)
        daily_ax.grid(True, axis="y", color=LINE, alpha=0.75)

        location_ax.barh(location["location"], location["vehicle_count"], color=ROSE, alpha=0.82)
        location_ax.set_title("Location Traffic Comparison", fontweight="bold")
        location_ax.set_xlabel("Vehicles")
        location_ax.set_ylabel("Location")
        location_ax.invert_yaxis()
        location_ax.grid(True, axis="x", color=LINE, alpha=0.75)

        self._place_figure(parent, fig)

    def _draw_insight_charts(self, parent, metrics):
        fig = Figure(figsize=(8, 4.8), dpi=100, facecolor=PANEL)
        speed_ax = fig.add_subplot(221)
        detail_ax = fig.add_subplot(222)
        weather_ax = fig.add_subplot(223)
        road_ax = fig.add_subplot(224)
        self._prepare_axes([speed_ax, detail_ax, weather_ax, road_ax])

        speed_by_hour = metrics["speed_by_hour"]
        speed_ax.plot(speed_by_hour["hour"], speed_by_hour["average_speed"], marker="D", color=BLUE, linewidth=2)
        speed_ax.fill_between(speed_by_hour["hour"], speed_by_hour["average_speed"], color=BLUE, alpha=0.08)
        speed_ax.set_title("Average Speed by Hour", fontweight="bold")
        speed_ax.set_xlabel("Hour")
        speed_ax.set_ylabel("Average Speed")
        speed_ax.grid(True, color=LINE, alpha=0.75)

        if metrics["congestion_by_hour"] is not None:
            congestion = metrics["congestion_by_hour"]
            detail_ax.plot(congestion["hour"], congestion["congestion_index"], marker="o", color=ROSE, linewidth=2)
            detail_ax.fill_between(congestion["hour"], congestion["congestion_index"], color=ROSE, alpha=0.1)
            detail_ax.set_title("Congestion Index by Hour", fontweight="bold")
            detail_ax.set_xlabel("Hour")
            detail_ax.set_ylabel("Congestion Index")
            detail_ax.grid(True, color=LINE, alpha=0.75)
        elif metrics["weather"] is not None:
            weather = metrics["weather"].head(6)
            detail_ax.bar(weather["weather"], weather["vehicle_count"], color=ACCENT, alpha=0.85)
            detail_ax.set_title("Traffic by Weather", fontweight="bold")
            detail_ax.set_xlabel("Weather")
            detail_ax.set_ylabel("Vehicles")
            detail_ax.grid(True, axis="y", color=LINE, alpha=0.75)
        else:
            df = self.current_df
            detail_ax.scatter(df["vehicle_count"], df["average_speed"], color=PRIMARY, alpha=0.55, s=22)
            detail_ax.set_title("Vehicle Count vs Average Speed", fontweight="bold")
            detail_ax.set_xlabel("Vehicle Count")
            detail_ax.set_ylabel("Average Speed")
            detail_ax.grid(True, color=LINE, alpha=0.75)

        if metrics["weather"] is not None:
            weather = metrics["weather"].head(6)
            weather_ax.bar(weather["weather"], weather["vehicle_count"], color=ACCENT, alpha=0.88)
            weather_ax.set_title("Traffic by Weather", fontweight="bold")
            weather_ax.set_xlabel("Weather")
            weather_ax.set_ylabel("Vehicles")
            weather_ax.tick_params(axis="x", rotation=15)
            weather_ax.grid(True, axis="y", color=LINE, alpha=0.75)
        else:
            location_speed = metrics["avg_speed_by_location"].head(6)
            weather_ax.barh(location_speed["location"], location_speed["average_speed"], color=ACCENT, alpha=0.88)
            weather_ax.set_title("Average Speed by Location", fontweight="bold")
            weather_ax.set_xlabel("Average Speed")
            weather_ax.set_ylabel("Location")
            weather_ax.grid(True, axis="x", color=LINE, alpha=0.75)

        if metrics["road_type"] is not None:
            road_type = metrics["road_type"].head(6)
            road_ax.pie(
                road_type["vehicle_count"],
                labels=road_type["road_type"],
                autopct="%1.0f%%",
                startangle=90,
                colors=[PRIMARY, ACCENT, BLUE, ROSE, "#7c3aed", "#14b8a6"],
                textprops={"fontsize": 8, "color": TEXT},
            )
            road_ax.set_title("Road Type Share", fontweight="bold")
            road_ax.set_ylabel("")
        else:
            df = self.current_df
            road_ax.hist(df["vehicle_count"], bins=12, color=ROSE, alpha=0.78)
            road_ax.set_title("Vehicle Count Distribution", fontweight="bold")
            road_ax.set_xlabel("Vehicle Count")
            road_ax.set_ylabel("Records")
            road_ax.grid(True, axis="y", color=LINE, alpha=0.75)

        self._place_figure(parent, fig)


if __name__ == "__main__":
    app = TrafficAnalyzerApp()
    app.mainloop()
