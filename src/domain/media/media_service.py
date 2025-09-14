import keras
# from keras.models import load_model
from tensorflow.keras.models import load_model
# from tensorflow.keras.layers import DepthwiseConv2D
from collections import Counter
import tempfile
import cv2
from PIL import Image, ImageOps
import numpy as np
import io
import os
from model.equipment_instruction import Equipment


# Path dasar project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, "../../../"))

MODEL_PATH = os.path.join(ROOT_DIR, "ai", "keras_model.h5")
LABELS_PATH = os.path.join(ROOT_DIR, "ai", "labels.txt")

# Custom layer handling
def custom_depthwise_conv2d(**kwargs):
    kwargs.pop("groups", None)  # hapus argumen 'groups' kalau ada
    return keras.layers.DepthwiseConv2D(**kwargs)

# def custom_depthwise_conv2d(**kwargs):
#     kwargs.pop("groups", None)
#     return DepthwiseConv2D(**kwargs)

# Load model sekali saja
model = load_model(
    MODEL_PATH,
    custom_objects={"DepthwiseConv2D": custom_depthwise_conv2d},
    compile=False
)

# Baca labels
with open(LABELS_PATH, "r") as f:
    class_names = f.readlines()

def predict_image(file, level):
    """
    Terima file (werkzeug FileStorage) dari request,
    proses dengan AI, lalu return hasil prediksi.
    """

    # Baca file ke PIL Image
    image = Image.open(io.BytesIO(file.read())).convert("RGB")
    print(image)
    # Resize sesuai input model (224x224)
    size = (224, 224)
    image = ImageOps.fit(image, size, Image.Resampling.LANCZOS)
    print(image)

    # Convert ke numpy
    image_array = np.asarray(image)

    # Normalisasi
    normalized_image_array = (image_array.astype(np.float32) / 127.5) - 1

    # Bentuk ke (1,224,224,3)
    data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)
    data[0] = normalized_image_array

    # Prediksi
    prediction = model.predict(data)
    index = np.argmax(prediction)
    class_name = class_names[index].strip()
    confidence_score = float(prediction[0][index])


    equipments_query = Equipment.select().where((Equipment.equipment_name == class_name))

    if level:  # kalau level ada (tidak None/null)
        equipments_query = equipments_query.where(Equipment.level == level)

    equipments = list(equipments_query)

    return {
        "data": [eq.__data__ for eq in equipments]
    }


def predict_video(file_storage, level):
    # Buat temporary file dari FileStorage
    with tempfile.NamedTemporaryFile(suffix=".mp4") as tmp:
        tmp.write(file_storage.read())
        tmp.flush()  # pastikan file tersimpan

        cap = cv2.VideoCapture(tmp.name)
        results = []
        frame_skip = 20
        frame_count = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % frame_skip == 0:
                # Convert ke PIL Image & preprocessing sama seperti image
                image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(image)
                image = ImageOps.fit(image, (224, 224), Image.Resampling.LANCZOS)
                image_array = np.asarray(image)
                normalized_image_array = (image_array.astype(np.float32) / 127.5) - 1
                data = np.expand_dims(normalized_image_array, axis=0)

                # Prediksi
                prediction = model.predict(data)
                index = np.argmax(prediction)
                class_name = class_names[index].strip()
                confidence_score = float(prediction[0][index])
                
                # Simpan hasil prediksi tiap frame
                results.append({
                    "class": class_name,
                    "confidence": confidence_score
                })
            frame_count += 1


        cap.release()
        if not results:
            return {"class": None, "count": 0, "avg_confidence": 0}

        # Hitung jumlah kemunculan tiap kelas
        counter = Counter([r["class"] for r in results])
        most_common_class, count = counter.most_common(1)[0]

        # Hitung rata-rata confidence kelas tersebut
        confidences = [r["confidence"] for r in results if r["class"] == most_common_class]
        avg_confidence = sum(confidences) / len(confidences)

        equipments_query = Equipment.select().where((Equipment.equipment_name == class_name))

        if level:  # kalau level ada (tidak None/null)
            equipments_query = equipments_query.where(Equipment.level == level)

        equipments = list(equipments_query)

        return {
            "data": [eq.__data__ for eq in equipments]
        }

        # return {
        #     "class": most_common_class,
        #     "count": count,
        #     "avg_confidence": avg_confidence
        # }



# from tensorflow.keras.models import load_model
# from tensorflow.keras.layers import DepthwiseConv2D
# from collections import Counter
# import tempfile
# import cv2
# from PIL import Image, ImageOps
# import numpy as np
# import io
# import os
# from model.equipment_instruction import Equipment

# # Path dasar project
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))  
# ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, "../../../"))

# MODEL_PATH = os.path.join(ROOT_DIR, "ai", "keras_model.h5")
# LABELS_PATH = os.path.join(ROOT_DIR, "ai", "labels.txt")

# def custom_depthwise_conv2d(**kwargs):
#     kwargs.pop("groups", None)  # hapus argumen 'groups' kalau ada
#     return DepthwiseConv2D(**kwargs)

# # Load model sekali saja
# model = load_model(
#     MODEL_PATH,
#     custom_objects={"DepthwiseConv2D": custom_depthwise_conv2d},
#     compile=False
# )

# # Baca labels
# with open(LABELS_PATH, "r") as f:
#     class_names = [line.strip() for line in f.readlines()]

# # Cek jumlah input model (single/multi input)
# model_inputs_count = len(model.inputs)
# print(f"[INFO] Model expects {model_inputs_count} input(s)")

# def _prepare_input(image: Image.Image):
#     """Preprocessing image jadi array siap prediksi."""
#     size = (224, 224)
#     image = ImageOps.fit(image, size, Image.Resampling.LANCZOS)
#     image_array = np.asarray(image).astype(np.float32)
#     normalized_image_array = (image_array / 127.5) - 1
#     data = np.expand_dims(normalized_image_array, axis=0)
    
#     # Jika model multi-input, duplikat input
#     if model_inputs_count > 1:
#         data = [data] * model_inputs_count
#     return data

# def predict_image(file, level=None):
#     """
#     Terima file (werkzeug FileStorage) dari request,
#     proses dengan AI, lalu return hasil prediksi.
#     """
#     image = Image.open(io.BytesIO(file.read())).convert("RGB")
#     data = _prepare_input(image)

#     # Prediksi
#     prediction = model.predict(data)
#     index = np.argmax(prediction)
#     class_name = class_names[index]
#     confidence_score = float(prediction[0][index])

#     # Query database
#     equipments_query = Equipment.select().where(Equipment.equipment_name == class_name)
#     if level:
#         equipments_query = equipments_query.where(Equipment.level == level)
#     equipments = list(equipments_query)

#     return {"data": [eq.__data__ for eq in equipments]}

# def predict_video(file_storage):
#     """Prediksi video, ambil frame setiap frame_skip."""
#     with tempfile.NamedTemporaryFile(suffix=".mp4") as tmp:
#         tmp.write(file_storage.read())
#         tmp.flush()

#         cap = cv2.VideoCapture(tmp.name)
#         results = []
#         frame_skip = 20
#         frame_count = 0

#         while True:
#             ret, frame = cap.read()
#             if not ret:
#                 break

#             if frame_count % frame_skip == 0:
#                 image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#                 image = Image.fromarray(image)
#                 data = _prepare_input(image)

#                 # Prediksi
#                 prediction = model.predict(data)
#                 index = np.argmax(prediction)
#                 class_name = class_names[index]
#                 confidence_score = float(prediction[0][index])

#                 results.append({
#                     "class": class_name,
#                     "confidence": confidence_score
#                 })
#             frame_count += 1

#         cap.release()
#         if not results:
#             return {"class": None, "count": 0, "avg_confidence": 0}

#         # Hitung jumlah kemunculan tiap kelas
#         counter = Counter([r["class"] for r in results])
#         most_common_class, count = counter.most_common(1)[0]

#         # Hitung rata-rata confidence kelas tersebut
#         confidences = [r["confidence"] for r in results if r["class"] == most_common_class]
#         avg_confidence = sum(confidences) / len(confidences)

#         return {
#             "class": most_common_class,
#             "count": count,
#             "avg_confidence": avg_confidence
#         }
