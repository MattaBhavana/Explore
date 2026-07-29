import sys
import pygame
# --- IGNORE ---
WINDOW_WIDTH = 920
WINDOW_HEIGHT = 760
FPS = 60
BACKGROUND = (246, 240, 228)
PANEL = (255, 251, 245)
GRID_LINE = (210, 198, 177)
TEXT = (54, 47, 39)
SUBTEXT = (118, 105, 88)
HINT = (96, 84, 68)

LEVELS = [
	{
		"name": "Starter",
		"size": 6,
		"paths": {
			"red": [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)],
			"blue": [(5, 0), (5, 1), (4, 1), (3, 1), (3, 2), (3, 3)],
			"green": [(0, 5), (1, 5), (1, 4), (1, 3), (2, 3), (2, 4), (3, 4)],
			"yellow": [(5, 5), (4, 5), (4, 4), (4, 3), (5, 3)],
			"purple": [(0, 2), (0, 3), (0, 4)],
			"orange": [(5, 2), (4, 2)],
		},
	},
	{
		"name": "Crossroads",
		"size": 7,
		"paths": {
			"red": [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (3, 2), (4, 2)],
			"blue": [(6, 0), (6, 1), (5, 1), (4, 1), (4, 0)],
			"green": [(0, 6), (1, 6), (1, 5), (1, 4), (2, 4), (3, 4), (4, 4)],
			"yellow": [(6, 6), (5, 6), (5, 5), (5, 4), (6, 4)],
			"purple": [(0, 2), (0, 3), (0, 4), (0, 5)],
			"orange": [(6, 2), (5, 2), (5, 3), (4, 3)],
		},
	},
	{
		"name": "Tangle",
		"size": 8,
		"paths": {
			"red": [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (3, 2), (4, 2), (4, 1), (4, 0)],
			"blue": [(7, 0), (7, 1), (6, 1), (5, 1), (5, 2), (5, 3), (4, 3)],
			"green": [(0, 7), (1, 7), (2, 7), (2, 6), (2, 5), (3, 5), (4, 5)],
			"yellow": [(7, 7), (6, 7), (5, 7), (5, 6), (5, 5), (6, 5), (7, 5)],
			"purple": [(0, 2), (0, 3), (0, 4), (1, 4), (1, 5)],
			"orange": [(7, 2), (6, 2), (6, 3), (6, 4)],
		},
	},
]

COLOR_MAP = {
	"red": (224, 78, 78),
	"blue": (65, 131, 215),
	"green": (68, 169, 110),
	"yellow": (224, 182, 56),
	"purple": (144, 94, 183),
	"orange": (232, 126, 44),
}


def grid_to_screen(origin_x, origin_y, cell_size, cell):
	x, y = cell
	return (
		origin_x + x * cell_size + cell_size // 2,
		origin_y + y * cell_size + cell_size // 2,
	)


def is_adjacent(first, second):
	return abs(first[0] - second[0]) + abs(first[1] - second[1]) == 1


class DotConnectGame:
	def __init__(self):
		pygame.init()
		pygame.display.set_caption("Color Link")
		self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
		self.clock = pygame.time.Clock()
		self.title_font = pygame.font.SysFont("georgia", 38, bold=True)
		self.body_font = pygame.font.SysFont("segoeui", 22)
		self.small_font = pygame.font.SysFont("segoeui", 18)
		self.level_index = 0
		self.active_color = None
		self.show_solution = False
		self.message = "Drag from one dot to its matching color."
		self.message_color = SUBTEXT
		self.load_level(self.level_index)

	def load_level(self, index):
		self.level_index = index % len(LEVELS)
		self.level = LEVELS[self.level_index]
		self.grid_size = self.level["size"]
		self.cell_size = min(540 // self.grid_size, 90)
		self.grid_origin_x = 80
		self.grid_origin_y = 150
		self.endpoints = {}
		self.endpoint_lookup = {}
		self.paths = {}
		for color_name, solution in self.level["paths"].items():
			start = solution[0]
			end = solution[-1]
			self.endpoints[color_name] = (start, end)
			self.endpoint_lookup[start] = color_name
			self.endpoint_lookup[end] = color_name
			self.paths[color_name] = []
		self.active_color = None
		self.message = "Connect each pair without crossing another color."
		self.message_color = SUBTEXT

	def reset_level(self):
		for color_name in self.paths:
			self.paths[color_name] = []
		self.active_color = None
		self.message = "Level reset."
		self.message_color = SUBTEXT

	def next_level(self):
		self.load_level(self.level_index + 1)

	def set_message(self, text, color=SUBTEXT):
		self.message = text
		self.message_color = color

	def get_cell_from_mouse(self, position):
		mouse_x, mouse_y = position
		local_x = mouse_x - self.grid_origin_x
		local_y = mouse_y - self.grid_origin_y
		if local_x < 0 or local_y < 0:
			return None
		grid_x = local_x // self.cell_size
		grid_y = local_y // self.cell_size
		if grid_x >= self.grid_size or grid_y >= self.grid_size:
			return None
		return int(grid_x), int(grid_y)

	def occupied_by_other_color(self, color_name, cell):
		for other_color, path in self.paths.items():
			if other_color != color_name and cell in path:
				return True
		return False

	def start_path(self, cell):
		color_name = self.endpoint_lookup.get(cell)
		if not color_name:
			return
		self.active_color = color_name
		self.paths[color_name] = [cell]
		self.set_message(f"Drawing {color_name.title()} path.")

	def extend_active_path(self, cell):
		if not self.active_color:
			return
		path = self.paths[self.active_color]
		if not path or cell == path[-1]:
			return
		last_cell = path[-1]
		if not is_adjacent(last_cell, cell):
			return
		if len(path) >= 2 and cell == path[-2]:
			path.pop()
			return
		if cell in path:
			self.paths[self.active_color] = path[: path.index(cell) + 1]
			return
		endpoint_color = self.endpoint_lookup.get(cell)
		if endpoint_color and endpoint_color != self.active_color:
			return
		if self.occupied_by_other_color(self.active_color, cell):
			return
		if endpoint_color == self.active_color and cell == path[0]:
			return
		self.paths[self.active_color].append(cell)

	def finish_path(self):
		if not self.active_color:
			return
		color_name = self.active_color
		path = self.paths[color_name]
		start, end = self.endpoints[color_name]
		if path and ((path[0] == start and path[-1] == end) or (path[0] == end and path[-1] == start)):
			self.set_message(f"{color_name.title()} connected.")
		self.active_color = None
		if self.is_solved():
			self.set_message("Puzzle solved. Press N for the next board.", COLOR_MAP["green"])

	def is_solved(self):
		for color_name, endpoints in self.endpoints.items():
			path = self.paths[color_name]
			if len(path) < 2:
				return False
			start, end = endpoints
			valid_orientation = (path[0] == start and path[-1] == end) or (path[0] == end and path[-1] == start)
			if not valid_orientation:
				return False
			if any(not is_adjacent(path[index], path[index + 1]) for index in range(len(path) - 1)):
				return False
		return True

	def handle_event(self, event):
		if event.type == pygame.QUIT:
			pygame.quit()
			sys.exit()
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_r:
				self.reset_level()
			elif event.key == pygame.K_n:
				self.next_level()
			elif event.key == pygame.K_h:
				self.show_solution = not self.show_solution
			elif event.key == pygame.K_ESCAPE:
				pygame.quit()
				sys.exit()
		if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			cell = self.get_cell_from_mouse(event.pos)
			if cell:
				self.start_path(cell)
		if event.type == pygame.MOUSEMOTION and self.active_color and event.buttons[0]:
			cell = self.get_cell_from_mouse(event.pos)
			if cell:
				self.extend_active_path(cell)
		if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
			self.finish_path()

	def draw_panel(self):
		panel_rect = pygame.Rect(32, 32, WINDOW_WIDTH - 64, WINDOW_HEIGHT - 64)
		pygame.draw.rect(self.screen, PANEL, panel_rect, border_radius=28)
		pygame.draw.rect(self.screen, GRID_LINE, panel_rect, width=2, border_radius=28)

		title = self.title_font.render("Color Link", True, TEXT)
		subtitle = self.body_font.render(
			f"Level {self.level_index + 1}: {self.level['name']}",
			True,
			SUBTEXT,
		)
		instructions = self.small_font.render(
			"Hold the mouse to connect matching dots. Keys: R reset, N next, H hint.",
			True,
			HINT,
		)
		message_surface = self.body_font.render(self.message, True, self.message_color)
		self.screen.blit(title, (80, 58))
		self.screen.blit(subtitle, (82, 102))
		self.screen.blit(instructions, (82, 126))
		self.screen.blit(message_surface, (80, 680))

	def draw_grid(self):
		grid_pixels = self.grid_size * self.cell_size
		grid_rect = pygame.Rect(self.grid_origin_x, self.grid_origin_y, grid_pixels, grid_pixels)
		pygame.draw.rect(self.screen, (250, 247, 240), grid_rect, border_radius=20)
		pygame.draw.rect(self.screen, GRID_LINE, grid_rect, width=2, border_radius=20)

		for offset in range(1, self.grid_size):
			x = self.grid_origin_x + offset * self.cell_size
			y = self.grid_origin_y + offset * self.cell_size
			pygame.draw.line(self.screen, GRID_LINE, (x, self.grid_origin_y), (x, self.grid_origin_y + grid_pixels), 1)
			pygame.draw.line(self.screen, GRID_LINE, (self.grid_origin_x, y), (self.grid_origin_x + grid_pixels, y), 1)

		if self.show_solution:
			for color_name, solution in self.level["paths"].items():
				points = [grid_to_screen(self.grid_origin_x, self.grid_origin_y, self.cell_size, cell) for cell in solution]
				pygame.draw.lines(self.screen, COLOR_MAP[color_name], False, points, max(8, self.cell_size // 4))

		for color_name, path in self.paths.items():
			if len(path) >= 2:
				points = [grid_to_screen(self.grid_origin_x, self.grid_origin_y, self.cell_size, cell) for cell in path]
				pygame.draw.lines(self.screen, COLOR_MAP[color_name], False, points, max(10, self.cell_size // 3))

		for color_name, endpoints in self.endpoints.items():
			color_value = COLOR_MAP[color_name]
			for cell in endpoints:
				center = grid_to_screen(self.grid_origin_x, self.grid_origin_y, self.cell_size, cell)
				pygame.draw.circle(self.screen, color_value, center, self.cell_size // 3)
				pygame.draw.circle(self.screen, (255, 255, 255), center, self.cell_size // 7)

	def draw_sidebar(self):
		legend_x = self.grid_origin_x + self.grid_size * self.cell_size + 50
		legend_y = self.grid_origin_y
		title = self.body_font.render("Pairs", True, TEXT)
		self.screen.blit(title, (legend_x, legend_y))
		for index, color_name in enumerate(self.level["paths"].keys()):
			color_value = COLOR_MAP[color_name]
			y = legend_y + 42 + index * 54
			pygame.draw.circle(self.screen, color_value, (legend_x + 18, y + 12), 12)
			label = self.body_font.render(color_name.title(), True, TEXT)
			status = "done" if self.paths[color_name] and self.paths[color_name][-1] in self.endpoints[color_name] and len(self.paths[color_name]) > 1 else "open"
			state = self.small_font.render(status, True, SUBTEXT)
			self.screen.blit(label, (legend_x + 42, y))
			self.screen.blit(state, (legend_x + 44, y + 24))

	def draw(self):
		self.screen.fill(BACKGROUND)
		self.draw_panel()
		self.draw_grid()
		self.draw_sidebar()
		pygame.display.flip()

	def run(self):
		while True:
			for event in pygame.event.get():
				self.handle_event(event)
			self.draw()
			self.clock.tick(FPS)


if __name__ == "__main__":
	DotConnectGame().run()
#when the game starts it should