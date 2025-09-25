import os
import sys
import argparse
import numpy as np
import torch
import cv2
from segment_anything import sam_model_registry, SamPredictor

# --- Глобальные переменные и состояние ---
# Словарь для хранения состояния каждого изображения
APP_STATE = {
    "points": [],
    "point_labels": [],
    "current_mask": None,
    "image": None,
    "predictor": None,
}
WINDOW_NAME = "SAM Annotator"

def get_image_files(directory):
    """Возвращает отсортированный список файлов изображений в директории."""
    files = [f for f in os.listdir(directory) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    return sorted(files)

def show_mask(mask, image, random_color=False):
    """Отображает маску поверх изображения."""
    if random_color:
        color = np.concatenate([np.random.random(3), np.array([0.6])], axis=0)
    else:
        color = np.array([30/255, 144/255, 255/255, 0.6]) # Синий с прозрачностью
    
    h, w = mask.shape[-2:]
    mask_image = mask.reshape(h, w, 1) * color.reshape(1, 1, -1)
    
    # Конвертируем изображение в float для смешивания
    blended = cv2.addWeighted(image.astype(np.float32), 1.0, (mask_image[:, :, :3] * 255).astype(np.float32), 0.5, 0)
    return blended.astype(np.uint8)

def draw_points(image, points, labels):
    """Рисует точки на изображении."""
    for point, label in zip(points, labels):
        # Зеленый для положительных, красный для отрицательных
        color = (0, 255, 0) if label == 1 else (0, 0, 255)
        cv2.circle(image, tuple(point), 5, color, -1)
    return image

def mouse_callback(event, x, y, flags, param):
    """Обработчик событий мыши."""
    global APP_STATE

    if event == cv2.EVENT_LBUTTONDOWN:
        # Левый клик - положительная точка
        APP_STATE["points"].append([x, y])
        APP_STATE["point_labels"].append(1)
        print(f"Добавлена положительная точка: ({x}, {y})")

    elif event == cv2.EVENT_RBUTTONDOWN:
        # Правый клик - отрицательная точка
        APP_STATE["points"].append([x, y])
        APP_STATE["point_labels"].append(0)
        print(f"Добавлена отрицательная точка: ({x}, {y})")

    # После добавления точки, запускаем предсказание
    if event in [cv2.EVENT_LBUTTONDOWN, cv2.EVENT_RBUTTONDOWN]:
        predict_mask()

def predict_mask():
    """Запускает предсказание маски на основе текущих точек."""
    global APP_STATE
    predictor = APP_STATE["predictor"]
    
    if not APP_STATE["points"]:
        APP_STATE["current_mask"] = None
        return

    input_points = np.array(APP_STATE["points"])
    input_labels = np.array(APP_STATE["point_labels"])

    masks, scores, logits = predictor.predict(
        point_coords=input_points,
        point_labels=input_labels,
        multimask_output=False,  # Получаем только одну, лучшую маску
    )
    
    APP_STATE["current_mask"] = masks[0]
    print("Маска обновлена.")

def reset_state():
    """Сбрасывает состояние для нового изображения."""
    global APP_STATE
    APP_STATE["points"] = []
    APP_STATE["point_labels"] = []
    APP_STATE["current_mask"] = None

def main(args):
    """Основная функция приложения."""
    global APP_STATE

    # Проверка директорий
    if not os.path.isdir(args.input_dir):
        print(f"Ошибка: Директория с изображениями не найдена: {args.input_dir}")
        sys.exit(1)
    os.makedirs(args.output_dir, exist_ok=True)

    # Настройка устройства
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Используется устройство: {device}")

    # Загрузка модели SAM
    print("Загрузка модели SAM...")
    sam = sam_model_registry[args.model_type](checkpoint=args.checkpoint)
    sam.to(device=device)
    predictor = SamPredictor(sam)
    APP_STATE["predictor"] = predictor
    print("Модель загружена.")

    image_files = get_image_files(args.input_dir)
    if not image_files:
        print(f"В директории {args.input_dir} не найдено изображений.")
        sys.exit(0)

    cv2.namedWindow(WINDOW_NAME)
    cv2.setMouseCallback(WINDOW_NAME, mouse_callback)
    
    current_image_idx = 0
    while current_image_idx < len(image_files):
        filename = image_files[current_image_idx]
        image_path = os.path.join(args.input_dir, filename)
        
        # Загрузка и подготовка нового изображения
        image = cv2.imread(image_path)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        APP_STATE["image"] = image
        
        # Установка изображения в SamPredictor
        print(f"\nОткрыто изображение: {filename}")
        predictor.set_image(image)
        reset_state()
        
        while True:
            # Создаем копию для отображения, чтобы не изменять оригинал
            display_image = APP_STATE["image"].copy()
            display_image = cv2.cvtColor(display_image, cv2.COLOR_RGBBGR) # обратно в BGR для OpenCV

            # Отображаем маску и точки
            if APP_STATE["current_mask"] is not None:
                display_image = show_mask(APP_STATE["current_mask"], display_image)
            display_image = draw_points(display_image, APP_STATE["points"], APP_STATE["point_labels"])
            
            cv2.imshow(WINDOW_NAME, display_image)
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'): # Выход
                cv2.destroyAllWindows()
                print("Выход.")
                return
            elif key == ord('n'): # Следующее изображение
                current_image_idx += 1
                break
            elif key == ord('c'): # Очистить точки
                reset_state()
                print("Точки сброшены.")
            elif key == ord('s'): # Сохранить маску
                if APP_STATE["current_mask"] is not None:
                    mask = (APP_STATE["current_mask"] * 255).astype(np.uint8)
                    base_name = os.path.splitext(filename)[0]
                    output_path = os.path.join(args.output_dir, f"{base_name}_mask.png")
                    cv2.imwrite(output_path, mask)
                    print(f"Маска сохранена в: {output_path}")
                else:
                    print("Нет маски для сохранения.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Интерактивный аннотатор изображений с использованием SAM.")
    parser.add_argument('--input_dir', type=str, required=True, help='Директория с исходными изображениями.')
    parser.add_argument('--output_dir', type=str, required=True, help='Директория для сохранения масок.')
    parser.add_argument('--model-type', type=str, default='vit_b', help='Тип модели SAM (например, vit_b, vit_l, vit_h).')
    parser.add_argument('--checkpoint', type=str, required=True, help='Путь к файлу с весами модели SAM.')
    
    args = parser.parse_args()
    main(args)
