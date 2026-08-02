import base64
import io

import face_recognition
import numpy as np
from PIL import Image


def base64_to_image_array(base64_string):
    """Ubah string base64 (dari kamera browser) menjadi numpy array RGB."""
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]

    image_bytes = base64.b64decode(base64_string)
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return np.array(image)


def get_face_encoding(image_array):
    """
    Ambil encoding wajah (128 angka) dari sebuah gambar.
    Return None kalau tidak ada wajah terdeteksi, atau ada lebih dari 1 wajah.
    """
    face_locations = face_recognition.face_locations(image_array)

    if len(face_locations) == 0:
        return None, "Wajah tidak terdeteksi. Pastikan wajah terlihat jelas di kamera."
    if len(face_locations) > 1:
        return None, "Terdeteksi lebih dari satu wajah. Pastikan hanya satu orang di depan kamera."

    encodings = face_recognition.face_encodings(image_array, known_face_locations=face_locations)
    return encodings[0], None


def find_best_match(unknown_encoding, known_people, tolerance=0.45):
    """
    Bandingkan encoding wajah baru dengan seluruh wajah terdaftar (known_people).
    known_people: list of Person (model) yang punya method get_encoding_list()
    Return: (person, distance) kalau cocok, atau (None, None) kalau tidak ada yang cocok.
    """
    if not known_people:
        return None, None

    known_encodings = [np.array(p.get_encoding_list()) for p in known_people]
    distances = face_recognition.face_distance(known_encodings, unknown_encoding)

    best_index = int(np.argmin(distances))
    best_distance = distances[best_index]

    if best_distance <= tolerance:
        return known_people[best_index], float(best_distance)

    return None, None
