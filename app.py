import tkinter as tk
from tkinter import messagebox, ttk

from vibrance import IntelVibranceController, VibranceError


class VibranceApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Intel Digital Vibrance")
        self.geometry("430x230")
        self.resizable(False, False)

        self.controller = IntelVibranceController()

        self.output_var = tk.StringVar()
        self.value_var = tk.IntVar(value=50)

        self._build_ui()
        self._load_outputs()

    def _build_ui(self) -> None:
        frame = ttk.Frame(self, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text="Adjust display vibrance for Intel-powered laptops (Linux xrandr or Windows)",
            wraplength=390,
        ).pack(anchor=tk.W, pady=(0, 12))

        ttk.Label(frame, text="Display Output:").pack(anchor=tk.W)
        self.output_combo = ttk.Combobox(frame, textvariable=self.output_var, state="readonly")
        self.output_combo.pack(fill=tk.X, pady=(4, 12))

        ttk.Label(frame, text="Vibrance (%):").pack(anchor=tk.W)
        self.slider = ttk.Scale(
            frame,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            variable=self.value_var,
        )
        self.slider.pack(fill=tk.X, pady=(4, 4))

        self.value_label = ttk.Label(frame, text="50")
        self.value_label.pack(anchor=tk.E, pady=(0, 12))
        self.slider.bind("<B1-Motion>", self._sync_value_label)
        self.slider.bind("<ButtonRelease-1>", self._sync_value_label)

        button_row = ttk.Frame(frame)
        button_row.pack(fill=tk.X)

        ttk.Button(button_row, text="Refresh Outputs", command=self._load_outputs).pack(
            side=tk.LEFT
        )
        ttk.Button(button_row, text="Apply", command=self._apply).pack(side=tk.RIGHT)

    def _sync_value_label(self, _event=None) -> None:
        self.value_label.config(text=str(int(self.value_var.get())))

    def _load_outputs(self) -> None:
        try:
            outputs = self.controller.get_connected_outputs()
        except VibranceError as exc:
            messagebox.showerror("Environment Error", str(exc))
            return
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", f"Failed to detect outputs:\n{exc}")
            return

        self.output_combo["values"] = outputs
        if outputs:
            self.output_combo.current(0)
        else:
            self.output_var.set("")

    def _apply(self) -> None:
        output = self.output_var.get()
        value = int(self.value_var.get())
        if not output:
            messagebox.showwarning("Missing output", "Please choose a display output first.")
            return

        try:
            self.controller.set_vibrance(output, value)
            messagebox.showinfo(
                "Success", f"Vibrance set to {value}% on output '{output}'."
            )
        except VibranceError as exc:
            messagebox.showerror("Unsupported", str(exc))
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", f"Could not apply vibrance:\n{exc}")


if __name__ == "__main__":
    app = VibranceApp()
    app.mainloop()
