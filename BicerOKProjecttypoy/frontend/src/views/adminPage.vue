<template>
     <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <div class="body">
        <h1>BicerOK</h1>
        <div class="add_product">
            <h3>Введите имя товара</h3>
            <input v-model="name" class="name">
            <h3>Введите описание товара:</h3>
            <textarea v-model="desc" class="desc"></textarea>
            <h3>Введите цену товара:</h3>
            <input v-model="price" class="name">
            <h3>Загрузите фото товара:</h3>
            <input type="file" id="file-upload" @change="handleFileUpload" accept="image/*" class="hidden-input">
            <label for="file-upload" class="custom-file-upload">
                {{ selectedFile ? '✅ Фото выбрано' : '📁 Выбрать файл' }}
            </label>
            <img v-if="previewUrl" :src="previewUrl" class="preview">
            <button @click="savePhoto" class="addbutton">Добавить товар</button>
            <h3 class="text">{{ text }}</h3>
        </div>
    </div>

</template>

<script setup>
import { ref } from 'vue'

const selectedFile = ref(null)
const previewUrl = ref(null)
let name = ref('')
let desc = ref('')
let price = ref('')
let text = ref('')
// 1. Когда пользователь выбрал файл
const handleFileUpload = (event) => {
    const file = event.target.files[0]

    // Добавляем проверку! Если файла нет (отмена выбора), выходим из функции
    if (!file) return

    selectedFile.value = file
    previewUrl.value = URL.createObjectURL(file)
}

const savePhoto = async () => {
    // .trim() убирает пробелы.
    const isNameValid = name.value.trim().length > 0;
    const isDescValid = desc.value.trim().length > 0;
    const isPriceValid = price.value.toString().trim().length > 0;
    const isFileValid = selectedFile.value !== null;

    if (isNameValid && isDescValid && isPriceValid && isFileValid) {
        text.value = ''; // Очищаем текст ошибки на экране
        const formData = new FormData();
        formData.append('file', selectedFile.value);
        formData.append('name', name.value);
        formData.append('desc', desc.value);
        formData.append('price', price.value);

        try {
            const response = await fetch('http://127.0.0.1:8000/upload_photo', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();
            if (result.status === 'success') {
                alert("✅ Товар успешно добавлен!");
                // Очищаем поля
                name.value = '';
                desc.value = '';
                price.value = '';
                selectedFile.value = null;
                previewUrl.value = null;
            }
        } catch (error) {
            alert("❌ Ошибка сервера. Проверь терминал Python!");
        }
    } else {
        text.value = '❗ Заполните все поля';
    }
}




</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Betania+Patmos&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Betania+Patmos&family=Caveat:wght@400..700&family=Comic+Relief:wght@400;700&family=Dancing+Script:wght@400..700&family=Marck+Script&family=Oi&family=Rubik+Distressed&display=swap');

.body {
    background-color: pink;
    width: 100%;
    min-height: 100vh;
    align-items: center;
    /* Все по центру по y*/
    display: flex;
    flex-direction: column;
    gap: 10px;
}


.add_product {
    width: 500px;
    height: 750px;
    border: 5px solid black;
    border-radius: 20px;
    text-align: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 10px;

}

h3 {
    color: purple;
    font-family: 'Comic Relief', sans-serif;
}

h1 {
    color: purple;
    font-family: "Betania Patmos", sans-serif;
}


.addbutton {
    width: 160px;
    height: 70px;
    font-size: 18px;
    background-color: blue;
    color: lightgreen;
    border-radius: 20px;
    margin: 10px;
}

.addbutton:hover {
    transform: scale(1.2);
    transition: transform 0.2s ease-in-out;

}

.name {
    width: 180px;
    height: 60px;
    font-size: 20px;
    border: 4px solid purple;
    background-color: pink;
    text-align: center;
    justify-content: center;
    align-items: center;
    border-radius: 15px;
    margin: 10px;
    color: black;
    font-family: 'Comic Relief', sans-serif;


}

.desc {
    width: 180px;
    height: 300px;
    font-size: 20px;
    border: 4px solid purple;
    background-color: pink;
    border-radius: 20px;
    margin: 10px;
    color: black;
    text-align: center;
    font-family: 'Comic Relief', sans-serif;
}

img {
    width: 160px;
    height: 600px;
    border-radius: 20px;
}

.text {
    color: red;
}

.hidden-input {
    display: none;
}

/* Стилизуем наш новый "кнопочный" label */
.custom-file-upload {
    display: inline-block;
    padding: 12px 20px;
    cursor: pointer;
    background-color: purple; /* В цвет твоего бренда */
    color: white;
    border-radius: 15px;
    font-family: 'Comic Relief', sans-serif;
    transition: background-color 0.3s, transform 0.2s;
    margin: 10px 0;
    border: 2px solid black;
}

.custom-file-upload:hover {
    background-color: #6a0dad;
    transform: scale(1.05);
}

.custom-file-upload:active {
    transform: scale(0.95);
}
</style>