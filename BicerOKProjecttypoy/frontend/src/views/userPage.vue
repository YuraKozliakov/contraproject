<template>
     <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <div class="body">
        <h1>BicerOK</h1>
        <h2>Доступные товары:</h2>
        <div v-for="(i, index) in list" :key="index" class="category-section">
            <div class="product">
                <img :src="i.photo">
                <h2>{{ i.name }}</h2>
                <h2>{{ i.desc }}</h2>
                <h2>Стоимость: {{ i.price }}</h2>
                <button class="buy" @click="buy">Договорится о покупке</button>
            </div>
           
        </div>
        <h3 class="notfound">{{ text }}</h3>

    </div>

</template>

<script setup>
import { useRouter } from 'vue-router'
import { ref, onMounted } from 'vue'
const router = useRouter()

let list = ref([])
let text = ref('')

const loadProducts = async () => {
    const response = await fetch('http://127.0.0.1:8000/get_products')
    const data = await response.json()
    if (data.length > 0) {
        list.value = data
        text.value = ''
    }
    else {
        text.value = '❗ Пока нет доступных товаров'
    }

}

const buy = () => {
    window.open('https://t.me/LaCooke', '_blank')
}

// Вызываем функцию, когда страница "собралась"
onMounted(loadProducts)

</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Betania+Patmos&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Betania+Patmos&family=Dancing+Script:wght@400..700&family=Rubik+Distressed&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Betania+Patmos&family=Caveat:wght@400..700&family=Dancing+Script:wght@400..700&family=Marck+Script&family=Oi&family=Rubik+Distressed&display=swap');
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
.category-section {
    width: 100%;
    align-items: center;
    /* Все по центру по y*/
    display: flex;
    flex-direction: column;
    gap: 10px;
}

h1 {
    color: purple;
    font-family: "Betania Patmos", sans-serif;
}

h2 {
    color: rgb(159, 8, 159);
    font-family: "Rubik Distressed", sans-serif;
}

.product {
    position: relative;
    border: 5px solid purple;
    box-shadow: 4px 4px 0 black;
    text-align: center;
    justify-content: center;
    align-items: center;
    border-radius: 20px;
    width: 290px;
    padding: 10px;
    margin-bottom: 15px;

}

h2 {
    font-family: "Caveat", sans-serif;

}

img {
    width: 200px;
    height: 350px;
    border-radius: 20px;
}


.notfound {
    color: red;

}

.buy {
    background-color: blue;
    color: rgb(79, 228, 79);
    justify-content: center;
    align-items: center;


}


.buy:hover {
    transform: scale(1.2);
    transition: transform 0.2s ease-in-out;
}
</style>