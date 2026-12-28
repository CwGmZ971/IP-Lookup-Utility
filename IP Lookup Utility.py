# GUI Imports
import tkinter as tk
import tkinter.messagebox as messagebox
import tkinter.ttk as ttk

# Allows multithreading
from threading import Thread

# Networking + misc libraries
from webbrowser import open as w_open
from appdirs import user_data_dir
from platform import python_version
from utils import (is_valid_ip_address, get_ip_info,
                   internet, format_json)
import public_ip
import requests
import atexit
import json
import time
import socket
import os


class IPLookupApp:
    """
    This class is organised in the following way:
    - __init__ method
    - GUI methods
    - IP Lookup methods
    - Cache methods
    - Update handling methods
    """
    def __init__(self):
        self.ip_entry = None
        self.context_menu = None
        self.website_entry = None
        self.cache = {}
        self.ver = "2.5.0"
        self.about_window = None
        self.root = tk.Tk()
        self.root.title(f"IP Lookup Application ({self.ver})")
        self.root.geometry("450x230")
        self.root.resizable(False, False)
        self.icon_path = "LOGO.ico"

        if os.path.exists(self.icon_path):
            self.root.iconbitmap(self.icon_path)
        else:
            self.icon_path = None

        self.ip_type_var = tk.IntVar(value=1)
        self.format_var = tk.IntVar(value=1)
        self.save_log_var = tk.BooleanVar(value=False)

        self.style = ttk.Style()
        self.create_mainWindow()
        self.root.bind("<Button-3>", self.show_context_menu)

        # Handle the window's own close button (X) while Tk is still alive,
        # so the "Log Saved" dialog has a live root to attach to.
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        # Fallback only: covers abnormal exits (e.g. no internet on launch).
        # notify=False because Tk may already be torn down by this point.
        atexit.register(self.save_cache, notify=False)

    def create_mainWindow(self):
        self.create_ip_type_frame()
        self.create_ip_entry_frame()
        self.create_website_entry_frame()
        self.create_format_frame()
        self.create_buttons_frame()
        self.create_context_menu()

    def create_ip_type_frame(self):
        ip_type_frame = ttk.Frame(self.root)
        ip_type_frame.pack(pady=12)
        ip_type_label = ttk.Label(ip_type_frame, text="IP Type:")
        ip_type_label.pack(side=tk.LEFT)
        ipv4_radio = ttk.Radiobutton(ip_type_frame, text="IPv4", variable=self.ip_type_var, value=1)
        ipv4_radio.pack(side=tk.LEFT)
        ipv6_radio = ttk.Radiobutton(ip_type_frame, text="IPv6", variable=self.ip_type_var, value=2)
        ipv6_radio.pack(side=tk.LEFT)

    def create_ip_entry_frame(self):
        ip_entry_frame = ttk.Frame(self.root)
        ip_entry_frame.pack(pady=12)
        ip_label = ttk.Label(ip_entry_frame, text="Enter IP Address:")
        ip_label.pack(side=tk.LEFT)
        self.ip_entry = ttk.Entry(ip_entry_frame)
        self.ip_entry.pack(side=tk.LEFT)

    def create_website_entry_frame(self):
        website_entry_frame = ttk.Frame(self.root)
        website_entry_frame.pack(pady=12)
        website_label = ttk.Label(website_entry_frame, text="Enter Website URL:")
        website_label.pack(side=tk.LEFT)
        self.website_entry = ttk.Entry(website_entry_frame)
        self.website_entry.pack(side=tk.LEFT)

    def create_format_frame(self):
        format_frame = ttk.Frame(self.root)
        format_frame.pack(pady=12)
        format_label = ttk.Label(format_frame, text="Format:")
        format_label.pack(side=tk.LEFT)
        friendly_format_radio = ttk.Radiobutton(format_frame, text="User-friendly", variable=self.format_var, value=1)
        friendly_format_radio.pack(side=tk.LEFT)
        full_format_radio = ttk.Radiobutton(format_frame, text="Full", variable=self.format_var, value=2)
        full_format_radio.pack(side=tk.LEFT)
        ttk.Label(format_frame, text=" " * 18).pack(side=tk.LEFT)
        save_log_checkbutton = ttk.Checkbutton(format_frame, text="Save Log", variable=self.save_log_var, onvalue=True, offvalue=False)
        save_log_checkbutton.pack(side=tk.LEFT)

    def create_buttons_frame(self):
        buttons_frame = ttk.Frame(self.root)
        buttons_frame.pack(pady=12)
        lookup_button = ttk.Button(buttons_frame, text="Lookup IP", command=self.ip_lookup)
        lookup_button.pack(side=tk.LEFT, padx=10)
        website_lookup_button = ttk.Button(buttons_frame, text="Website IP Lookup", command=self.website_ip_lookup)
        website_lookup_button.pack(side=tk.LEFT, padx=10)
        own_ip_button = ttk.Button(buttons_frame, text="Own IP Lookup", command=self.own_ip_lookup)
        own_ip_button.pack(side=tk.LEFT, padx=10)
        help_button = ttk.Button(buttons_frame, text="IP Format Help",
                                 command=lambda: w_open("https://en.wikipedia.org/wiki/IP_address"))
        help_button.pack(side=tk.LEFT, padx=10)

    def create_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="About", command=self.show_about_window)

    def show_about_window(self):
        # Stops the user from spawning more than a single about window instance
        if self.about_window is not None and tk.Toplevel.winfo_exists(self.about_window):
            if not self.about_window.winfo_viewable():
                self.about_window.deiconify()
            self.about_window.lift()
            self.about_window.focus_force()
            return

        self.about_window = tk.Toplevel(self.root)
        self.about_window.title("About")
        self.about_window.geometry("280x180")
        self.about_window.resizable(False, False)
        if self.icon_path:
            self.about_window.iconbitmap(self.icon_path)

        py_ver = python_version()
        about_text = (
            f"IP Lookup App:  {self.ver}\n"
            f"Python Version: {py_ver}\n"
            "Lookups: ip-api.com (backup: ipwho.is)\n"
            "Check the README.md file for details.\n"
            "Created by CwGmZ971 (Under MIT License)"
        )

        about_label = ttk.Label(self.about_window, text=about_text)
        about_label.pack(pady=10)

        update_button = ttk.Button(self.about_window, text="Check for Updates", command=self.check_latest_version)
        update_button.pack(pady=5)

        github_button = ttk.Button(self.about_window, text="GitHub Repository",
                                   command=lambda: w_open("https://github.com/CwGmZ971/IP-Lookup-Utility"))
        github_button.pack(pady=5)

    def show_context_menu(self, event: tk.Event):
        # If the click occurred on a blank space
        if event.widget == self.root:
            try:
                self.context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.context_menu.grab_release()

    def get_response(self, ip: str) -> dict:
        if ip in self.cache:
            response = self.cache[ip]
        else:
            response = get_ip_info(ip)
            self.cache[ip] = response
        return response

    # ------------------------------------------------------------------
    # Background-work helper
    # ------------------------------------------------------------------
    def show_please_wait_window(self, message: str = "Request sent. Please wait...") -> tk.Toplevel:
        """Create and return a standalone 'please wait' window.

        Returning the window (instead of stashing it on self) means two
        concurrent background operations can never clobber each other's
        reference to it.
        """
        window = tk.Toplevel(self.root)
        window.title("Please Wait")
        window.geometry("200x100")
        window.resizable(False, False)

        if self.icon_path:
            window.iconbitmap(self.icon_path)

        label = ttk.Label(window, text=message)
        label.pack(pady=20)
        window.update_idletasks()
        return window

    def run_with_wait_window(self, work, on_done, message: str = "Request sent. Please wait..."):
        """Run `work()` on a background thread with a 'please wait' window.

        `work` takes no arguments and returns a result (or raises).
        `on_done(result=None, error=None)` is invoked back on the MAIN
        thread once `work` finishes, via `root.after`, since Tkinter
        widgets must only ever be touched from the main thread.
        """
        wait_window = self.show_please_wait_window(message)

        def worker():
            try:
                result = work()
            except Exception as e:  # noqa: BLE001 - surfaced to the user via on_done
                # Bind e now: Python deletes it when this block ends, before the lambda runs.
                self.root.after(0, lambda err=e: self._finish_background(wait_window, on_done, error=err))
            else:
                self.root.after(0, lambda: self._finish_background(wait_window, on_done, result=result))

        Thread(target=worker, daemon=True).start()

    def _finish_background(self, wait_window, on_done, result=None, error=None):
        wait_window.destroy()
        on_done(result=result, error=error)

    # ------------------------------------------------------------------
    # IP Lookup methods
    # ------------------------------------------------------------------
    def ip_lookup(self):
        if internet():
            ip_type = self.ip_type_var.get()
            ip = self.ip_entry.get()
            self.ip_entry.delete(0, tk.END)
            if not ip:
                messagebox.showerror("Error", "Nothing entered in IP input box")
                return
            elif ip_type == 1 and not is_valid_ip_address(ip, 1):
                messagebox.showerror("Error", "Invalid IPv4 address format. Please try again.")
                return
            elif ip_type == 2 and not is_valid_ip_address(ip, 2):
                messagebox.showerror("Error", "Invalid IPv6 address format. Please try again.")
                return

            def work():
                return self.get_response(ip)

            def done(result=None, error=None):
                if error is not None:
                    messagebox.showerror("Error", str(error))
                else:
                    self.display_ip_info(result)

            self.run_with_wait_window(work, done)

    def website_ip_lookup(self):
        if internet():
            website_url = self.website_entry.get()
            self.website_entry.delete(0, tk.END)
            if len(website_url) == 0:
                messagebox.showerror("Error", "Nothing entered in website text box")
                return
            elif "." not in website_url or len(website_url) <= 3:
                messagebox.showerror("Error", "Website format is incorrect. Please try again.")
                return

            def work():
                ip = socket.gethostbyname(website_url)
                return self.get_response(ip)

            def done(result=None, error=None):
                if isinstance(error, socket.gaierror):
                    messagebox.showerror("Error", "The website you entered doesn't exist.")
                elif error is not None:
                    messagebox.showerror("Error", str(error))
                else:
                    self.display_ip_info(result)

            self.run_with_wait_window(work, done)

    def own_ip_lookup(self):
        if internet():
            def work():
                ip = public_ip.get(timeout=5)
                return self.get_response(ip)

            def done(result=None, error=None):
                if error is not None:
                    messagebox.showerror("Error", str(error))
                else:
                    self.display_ip_info(result)

            self.run_with_wait_window(work, done)

    def display_ip_info(self, response: dict):
        if response['status'] == 'success':
            format_type = self.format_var.get()
            if format_type == 1:
                info = (f"Country: {response['country']}\n"
                        f"Region Name: {response['regionName']}\n"
                        f"City: {response['city']}\n"
                        f"ISP: {response['isp']}")
                messagebox.showinfo(f"IP Lookup Application ({self.ver})", info)
            elif format_type == 2:
                response_copy = response.copy()
                response_copy.pop("status", None)
                formatted_info = format_json(response_copy)
                messagebox.showinfo(f"IP Lookup Application ({self.ver})", formatted_info)
        else:
            messagebox.showerror("Error", f"An unexpected error occurred: {response['message']}")

    # ------------------------------------------------------------------
    # Cache methods
    # ------------------------------------------------------------------
    def on_close(self):
        """Runs while Tk is still alive, so it's safe to pop up dialogs."""
        self.save_cache(notify=True)
        self.root.destroy()

    def save_cache(self, notify: bool = True):
        if self.save_log_var.get() and self.cache:
            try:
                logs_dir = os.path.join(user_data_dir(appname="IP Lookup Utility"), "logs")
                if not os.path.exists(logs_dir):
                    os.makedirs(logs_dir)

                cache_log_path = os.path.join(logs_dir, "cache_log.txt")
                with open(cache_log_path, "a+") as file:
                    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
                    file.write(f"Cache saved at: {timestamp}\n")
                    for ip, data in self.cache.items():
                        entry = {k: v for k, v in data.items() if k not in ("status", "query")}
                        file.write(f"IP Address: {ip}\n")
                        file.write(json.dumps(entry, indent=4))
                        file.write("\n")
                    file.write("\n")
                if notify:
                    messagebox.showinfo("Log Saved", f"Saved log to location: {cache_log_path}")
            except Exception as e:
                if notify:
                    messagebox.showerror("Error", f"Failed to save cache log: {str(e)}")
                else:
                    # Tk may already be gone (atexit fallback) - don't risk a
                    # second crash by popping up a dialog; just report it.
                    print(f"Failed to save cache log: {str(e)}")

    # ------------------------------------------------------------------
    # Update handling methods
    # ------------------------------------------------------------------
    def download_update(self, download_url: str, latest_version: str):
        downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        update_zip_path = os.path.join(downloads_dir, f"IP Lookup Utility ({latest_version}).zip")

        def work():
            try:
                response = requests.get(download_url, stream=True, timeout=15)
            except requests.RequestException as e:
                raise RuntimeError(f"An error occurred while downloading the update: {str(e)}") from e

            if response.status_code != 200:
                raise RuntimeError(f"Failed to download the update. (Error Code: {response.status_code})")

            try:
                block_size = 8192
                with open(update_zip_path, 'wb') as file:
                    for chunk in response.iter_content(chunk_size=block_size):
                        if chunk:
                            file.write(chunk)
            except Exception as e:
                if os.path.exists(update_zip_path):
                    os.remove(update_zip_path)
                raise RuntimeError(f"An error occurred while downloading the update: {str(e)}") from e

            return update_zip_path

        def done(result=None, error=None):
            if error is not None:
                if os.path.exists(update_zip_path):
                    os.remove(update_zip_path)
                messagebox.showerror("Error", str(error))
            else:
                messagebox.showinfo("Download Complete", f"Update downloaded to {result}.")

        # This always creates the wait window BEFORE any network call, and
        # run_with_wait_window guarantees it is destroyed exactly once,
        # regardless of which branch (success / bad status / exception) runs.
        self.run_with_wait_window(work, done, message="Downloading update. Please wait...")

    def check_latest_version(self):
        if internet():
            try:
                response = requests.get(
                    "https://api.github.com/repos/CwGmZ971/IP-Lookup-Utility/releases/latest",
                    timeout=10,
                )
                if response.status_code == 200:
                    data = response.json()
                    latest_version = data["tag_name"]
                    if latest_version[1:] != self.ver:
                        download_url = data.get("zipball_url")
                        result = messagebox.askyesno("Update Available",
                                                     f"New version {latest_version} is available. Do you want to download it now?")
                        if result:
                            self.download_update(download_url, latest_version)
                    else:
                        messagebox.showinfo("Up to Date", "You are using the latest version.")
                else:
                    messagebox.showerror("Error",
                                         f"Failed to check for updates. Please try again later. (HTTP Error Code: {response.status_code})")
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")

    def run(self):
        if internet():
            self.root.mainloop()
        else:
            self.root.destroy()


if __name__ == "__main__":
    app = IPLookupApp()
    app.run()