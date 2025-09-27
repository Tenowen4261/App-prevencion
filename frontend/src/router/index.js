// frontend/src/router/index.js
import Vue from "vue";
import Router from "vue-router";

import Home from "../views/Home.vue";
import Login from "../views/Login.vue";
import Admin from "../views/Admin.vue";
import Moderador from "../views/Moderador.vue";
import Reportar from "../views/Reportar.vue";

Vue.use(Router);

const router = new Router({
  mode: "history",
  routes: [
    // 👇 Home ya no requiere autenticación
    { path: "/", name: "Home", component: Home },

    { path: "/login", name: "Login", component: Login },

    {
      path: "/admin",
      name: "Admin",
      component: Admin,
      meta: { requiresAuth: true, roles: ["admin"] }
    },
    {
      path: "/moderador",
      name: "Moderador",
      component: Moderador,
      meta: { requiresAuth: true, roles: ["admin", "moderador"] }
    },
    {
      path: "/reportar",
      name: "Reportar",
      component: Reportar,
      meta: { requiresAuth: true, roles: ["admin", "moderador", "usuario"] }
    }
  ]
});

// Guard global para autenticación y roles
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem("token");
  const role = localStorage.getItem("role");

  if (to.meta.requiresAuth && !token) {
    return next({ name: "Login" });
  }

  const allowedRoles = to.meta.roles || [];
  if (allowedRoles.length && !allowedRoles.includes(role)) {
    return next({ name: "Home" });
  }

  return next();
});

export default router;
