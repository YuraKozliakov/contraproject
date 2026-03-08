<template>
     <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <div class="body">
        <div class="loginborder">
            <h3>Введите логин</h3>
            <input v-model="login" class="input">
            <h3>Введите пароль</h3>
            <input v-model="password" class="input" type="password">
            <button class="enter-button" @click="loginuser">Войти</button>
            <h5 class="wrong">{{ text }}</h5>
            <router-link to="/singin" class="enter">Нет аккаунта? Зарегестрироваться</router-link>

        </div>

    </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ref } from 'vue'
const router = useRouter()
let password = ref('')
let login = ref('')
let text = ref('')

async function loginuser() {
    const response = await fetch('http://127.0.0.1:8000/login', {
        method: 'POST', // Теперь это POST
        headers: {
            'Content-Type': 'application/json' // Обязательно говорим, что шлем JSON
        },
        body: JSON.stringify({
            login: login.value,    // Поля должны называться так же, 
            password: password.value // как в классе Achievement в Python
        })
    })
    const finaldata = await response.json()
    if (finaldata.status == 'false') {
        text.value = '❗Неверный логин или пароль'
    }
    else {
        alert("Успешный вход!")
        text.value = ''
        router.push('/userpage')
    }


}


</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Betania+Patmos&family=Dancing+Script:wght@400..700&family=Marck+Script&family=Oi&family=Rubik+Distressed&display=swap');

.body {
    background-color: aqua;
    width: 100%;
    min-height: 100vh;
    justify-content: center;
    /* Все по центру по x*/
    align-items: center;
    /* Все по центру по y*/
    display: flex;
    flex-direction: column;
}

.loginborder {
    width: 200px;
    height: 350px;
    text-align: center;
    align-items: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
    border: 3px solid palevioletred;
    box-shadow: 4px 4px 0 black;
    border-radius: 10px;

}

h3 {
    color: purple;

}

.input {
    width: 187px;
    height: 37px;
    margin: 6px;
    border-radius: 14px;
    background-color: aqua;
    border: 4px solid purple;
    color: black;
    font-size: 22px;
    padding: 7px;
    text-align: center;
}

.input:focus {
    border: 4px solid pink;
}

.enter-button {
    width: 160px;
    height: 50px;
    border-radius: 15px;
    background-color: purple;
    color: aqua;
    margin: 20px;
    border: 3px solid black;
    text-align: center;
    align-items: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
    font-size: 15px;


}

.enter-button:hover {
    transform: scale(1.15);
    transition: transform 0.3s ease-in-out;

}

p {
    font-size: 15px;
    color: blue;
}

h5 {
    color: red;
}
</style>