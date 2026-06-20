import { createApp } from 'vue'
import Antd from 'ant-design-vue'
import dayjs from 'dayjs'
import 'dayjs/locale/zh-cn'
import App from './App.vue'
import router from './router'
import 'ant-design-vue/dist/reset.css'
import './assets/styles/reset.css'
import './assets/styles/theme.css'
import './assets/styles/global.css'

dayjs.locale('zh-cn')

createApp(App)
  .use(router)
  .use(Antd)
  .mount('#app')
