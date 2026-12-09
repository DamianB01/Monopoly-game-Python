"""
Ekran logowania / rejestracji.
"""

import pygame
import sys

class LoginScreen:
    FIELD_W, FIELD_H = 320, 45

    def __init__(self, screen, auth):
        self.screen = screen
        self.auth = auth
        self.font_main = pygame.font.SysFont("Arial", 50, bold=True)
        self.font_sub = pygame.font.SysFont("Arial", 28)
        self.font_small = pygame.font.SysFont("Arial", 20)

        try:
            self.background = pygame.image.load("images/background.jpg")
            self.background = pygame.transform.scale(self.background, screen.get_size())
        except Exception:
            self.background = pygame.Surface(screen.get_size())
            self.background.fill((40, 40, 40))

        self._reset_form("LOGIN")

    def _reset_form(self, mode):
        self.mode = mode
        self.values = {"user": "", "pass": "", "pass2": ""}
        self.focus = "user"
        self.message = ""
        self.message_ok = False

    def _fields(self):
        fields = [("user", "Login", False), ("pass", "Hasło", True)]
        if self.mode == "REGISTER":
            fields.append(("pass2", "Powtórz hasło", True))
        return fields

    def _text(self, text, font, color, x, y):
        img = font.render(text, True, color)
        rect = img.get_rect(center=(x, y))
        self.screen.blit(img, rect)
        return rect

    def _button(self, text, font, x, y, active, inactive=(255, 255, 255)):
        hovered_probe = font.render(text, True, inactive).get_rect(center=(x, y))
        hovered = hovered_probe.collidepoint(pygame.mouse.get_pos())
        img = font.render(text, True, active if hovered else inactive)
        self.screen.blit(img, hovered_probe)
        return hovered_probe

    def _submit(self):
        user, pw = self.values["user"], self.values["pass"]
        if self.mode == "LOGIN":
            ok, result = self.auth.login(user, pw)
            if ok:
                return result
            self.message, self.message_ok = result, False
        else:
            if pw != self.values["pass2"]:
                self.message, self.message_ok = "Hasła się różnią", False
                return None
            ok, msg = self.auth.register(user, pw)
            if ok:
                login = user
                self._reset_form("LOGIN")
                self.values["user"] = login
                self.focus = "pass"
                self.message, self.message_ok = "Konto utworzone - zaloguj się", True
            else:
                self.message, self.message_ok = msg, False
        return None

    def run(self):
        clock = pygame.time.Clock()
        cx = self.screen.get_width() // 2

        while True:
            self.screen.blit(self.background, (0, 0))
            overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            self.screen.blit(overlay, (0, 0))

            self._text("MONOPOLY", self.font_main, (255, 215, 0), cx, 100)
            title = "Logowanie" if self.mode == "LOGIN" else "Rejestracja"
            self._text(title, self.font_sub, (255, 255, 255), cx, 180)

            field_rects = {}
            y = 260
            for key, label, secret in self._fields():
                self._text(label, self.font_small, (200, 200, 200), cx, y - 42)
                rect = pygame.Rect(0, 0, self.FIELD_W, self.FIELD_H)
                rect.center = (cx, y)
                active = self.focus == key
                color = (0, 255, 0) if active else (255, 255, 255)
                pygame.draw.rect(self.screen, (20, 20, 20), rect, border_radius=8)
                pygame.draw.rect(self.screen, color, rect, 2, border_radius=8)

                shown = "•" * len(self.values[key]) if secret else self.values[key]
                if active and (pygame.time.get_ticks() // 500) % 2 == 0:
                    shown += "|"
                img = self.font_sub.render(shown, True, color)
                self.screen.blit(img, img.get_rect(midleft=(rect.x + 12, rect.centery)))
                field_rects[key] = rect
                y += 95

            if self.message:
                col = (0, 255, 0) if self.message_ok else (255, 100, 100)
                self._text(self.message, self.font_small, col, cx, y - 35)

            submit_text = "ZALOGUJ" if self.mode == "LOGIN" else "ZAŁÓŻ KONTO"
            btn_submit = self._button(submit_text, self.font_main, cx, y + 40, (255, 255, 0))
            switch_text = ("Nie masz konta? Zarejestruj się" if self.mode == "LOGIN" else "Masz konto? Zaloguj się")
            btn_switch = self._button(switch_text, self.font_small, cx, y + 110, (100, 100, 255), (180, 180, 255))

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    keys = [k for k, _, _ in self._fields()]
                    if event.key == pygame.K_TAB:
                        step = -1 if event.mod & pygame.KMOD_SHIFT else 1
                        self.focus = keys[(keys.index(self.focus) + step) % len(keys)]
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if self.focus != keys[-1]:
                            self.focus = keys[keys.index(self.focus) + 1]
                        else:
                            result = self._submit()
                            if result:
                                return result
                    elif event.key == pygame.K_BACKSPACE:
                        self.values[self.focus] = self.values[self.focus][:-1]
                    else:
                        limit = 12 if self.focus == "user" else 32
                        ch = event.unicode
                        if ch and ch.isprintable() and len(self.values[self.focus]) < limit:
                            self.values[self.focus] += ch

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for key, rect in field_rects.items():
                        if rect.collidepoint(event.pos):
                            self.focus = key
                    if btn_submit.collidepoint(event.pos):
                        result = self._submit()
                        if result:
                            return result
                    elif btn_switch.collidepoint(event.pos):
                        self._reset_form("REGISTER" if self.mode == "LOGIN" else "LOGIN")

            clock.tick(60)