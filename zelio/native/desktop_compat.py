"""Compatibility shim for the pinned hidden desktop worker."""

from pathlib import Path
from subprocess import list2cmdline
from time import monotonic, sleep


def wait_for(probe, description, seconds=10):
    deadline = monotonic() + seconds
    while monotonic() < deadline:
        result = probe()
        if result:
            return result
        sleep(0.1)
    raise RuntimeError(f"Timed out waiting for {description}")


def install():
    import ctypes
    import hidden_desktop as upstream
    import win32con
    import win32gui as gui

    class Desktop(upstream.HiddenDesktopSession):
        running = False

        def own_window(self, predicate):
            for handle in self.find_windows_for_pid(self._proc_info.dwProcessId):
                if predicate(self._call(gui.GetWindowText, handle)):
                    return handle
            return None

        def menu_contains(self, name):
            def inspect():
                menu = gui.GetMenu(self.main_hwnd)
                if not menu:
                    return False
                for index in range(gui.GetMenuItemCount(menu)):
                    label = ctypes.create_unicode_buffer(256)
                    upstream.user32.GetMenuStringW(menu, index, label, len(label), 1024)
                    if label.value.replace("&", "").strip() == name:
                        return True
                return False

            return self._call(inspect)

        def open_zelio(self, file_path=None, exe_path=None, wait=3):
            if not file_path or not exe_path:
                raise RuntimeError("An explicit staged project and editor are required")
            filename = Path(file_path).name.casefold()
            self.launch(list2cmdline([exe_path, file_path]), wait=0.1)
            self.main_hwnd = wait_for(
                lambda: self.own_window(lambda title: "zeliosoft" in title.casefold()
                                       and filename in title.casefold()),
                "the staged project window",
            )
            if self.menu_contains("Mode"):
                self.english = True
            elif self.menu_contains("Modo"):
                self.english = False
            else:
                raise RuntimeError("Unsupported editor menu language")
            return self.main_hwnd

        def enter_simulation(self):
            if not self.english:
                return super().enter_simulation()
            self.click_menu_path(self.main_hwnd, "Mode", "Simulation")
            result = wait_for(
                lambda: self.menu_contains("Simulation") or self.own_window(
                    lambda title: title == "Compilation results"),
                "the compilation result or Simulation menu",
            )
            if result is not True:
                button = self._call(gui.GetDlgItem, result, win32con.IDOK)
                if (not button or not self._call(gui.IsWindowEnabled, button)
                        or self._call(gui.GetWindowText, button).replace("&", "") != "OK"):
                    raise RuntimeError("Compilation results cannot be acknowledged")
                self._call(gui.PostMessage, result, win32con.WM_COMMAND, win32con.IDOK, button)
            wait_for(lambda: self.menu_contains("Simulation"), "the compiled Simulation menu")

        def press_run(self):
            if self.english:
                self.click_menu_path(self.main_hwnd, "Simulation", "Init and Run")
            else:
                super().press_run()
            self.running = True

        def stop_simulation(self):
            if self.english:
                self.click_menu_path(self.main_hwnd, "Simulation", "Stop")
            else:
                super().stop_simulation()
            self.running = False

        def _find_dig_panel(self, title):
            if self.english:
                title = {"Entradas DIG": "Discrete inputs", "Salidas DIG": "Discrete outputs"}.get(title, title)
            return super()._find_dig_panel(title)

        @staticmethod
        def _names_for_count(prefix, count):
            if prefix == "I" and count == 16:
                return ["I" + suffix for suffix in "123456789ABCDEFG"]
            if prefix == "Q" and count == 10:
                return ["Q" + suffix for suffix in "123456789A"]
            return original_class._names_for_count(prefix, count)

        def screenshot(self, hwnd, save_path):
            if not self.running or hwnd != self.main_hwnd:
                return super().screenshot(hwnd, save_path)
            from PIL import Image

            panels = []
            for title in ("Entradas DIG", "Salidas DIG"):
                window = self._find_dig_panel(title)
                width, height, pixels = self._call(self._capture, window)
                panels.append(Image.frombuffer("RGB", (width, height), pixels, "raw", "BGRX", 0, 1))
            inputs, outputs = panels
            image = Image.new("RGB", (inputs.width + outputs.width, max(inputs.height, outputs.height)))
            image.paste(inputs, (0, 0))
            image.paste(outputs, (inputs.width, 0))
            image.save(save_path, format="PNG")
            return save_path

    original_class = upstream.HiddenDesktopSession
    upstream.HiddenDesktopSession = Desktop
