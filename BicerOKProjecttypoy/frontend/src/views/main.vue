<template>
   <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <div class="body">
    <meta charset="UTF-8">
    <link rel="stylesheet" href="./static/index.css">
    <title>BicerOK</title>

    <h1 class="title">BicerOK</h1>
    <button class="enter" @click="admin">Войти как админ</button>
    <button class="enter" @click="user">Войти как пользователь</button>
  </div>

</template>

<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()
async function user() {
  router.push('/user')

}

async function admin() {
  router.push('/admin')
  
}

</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Betania+Patmos&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Betania+Patmos&family=Dancing+Script:wght@400..700&family=Rubik+Distressed&display=swap');

.body {
  background-color: pink;
  width: 100%;
  min-height: 100vh;
  justify-content: center;
  /* Все по центру по x*/
  align-items: center;
  /* Все по центру по y*/
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.title {
  color: purple;
  font-family: "Betania Patmos", sans-serif;
  margin-bottom: 20px;
}

.enter {
  background-color: aqua;
  width: 260px;
  height: 60px;
  color: rgb(159, 8, 159);
  font-family: "Rubik Distressed", sans-serif;


}

.enter:hover {
  transform: scale(1.2);
  transition: transform 0.2s ease-in-out;
}
</style>