<template>
  <el-container class="main-container">
    <el-header class="header">
      <h1>研究生实验室管理系统</h1>
    </el-header>
    <el-main class="main-content">
      <Home />
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import Home from './views/Home.vue'
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.main-container {
  min-height: 100vh;
}

.header {
  background-color: #409eff;
  color: white;
  display: flex;
  align-items: center;
  padding: 0 20px;
}

.main-content {
  padding: 20px;
  background-color: #f5f7fa;
}
</style>