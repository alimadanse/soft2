import { defineStore } from "pinia";
import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000/api";
const API_ROOT_URL = API_BASE_URL.replace(/\/api\/?$/, "");

const normalizeImageUrl = (image) => {
  if (!image) {
    return image;
  }
  if (image.startsWith("http://") || image.startsWith("https://")) {
    return image;
  }
  const prefix = image.startsWith("/") ? "" : "/";
  return `${API_ROOT_URL}${prefix}${image}`;
};

const getStockValue = (product) => {
  const stock = Number(product?.stock);
  return Number.isFinite(stock) ? stock : 0;
};

const isInStock = (product) => getStockValue(product) > 0;

const sanitizeCartItems = () => {
  try {
    const raw = JSON.parse(localStorage.getItem("cartItems") || "[]");
    if (!Array.isArray(raw)) {
      return [];
    }
    return raw
      .filter((item) => item && item.product && item.product.id)
      .map((item) => ({
        ...item,
        quantity: Math.max(1, Number(item.quantity) || 1),
        price: Number(item.price || item.product?.price || 0),
      }));
  } catch (error) {
    return [];
  }
};

const api = axios.create({
  baseURL: API_BASE_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const useCartStore = defineStore("cart", {
  state: () => ({
    cartItems: sanitizeCartItems(),
    products: [],
    filters: {
      categoryId: null,
      size: "",
    },
    user: null,
    token: localStorage.getItem("token") || "",
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
    cartCount: (state) =>
      state.cartItems.reduce((sum, item) => sum + item.quantity, 0),
    cartTotal: (state) =>
      state.cartItems.reduce(
        (sum, item) =>
          sum + item.quantity * Number(item.price || item.product?.price || 0),
        0
      ),
    filteredProducts: (state) =>
      state.products.filter((product) => {
        const matchCategory =
          !state.filters.categoryId ||
          product.category === state.filters.categoryId;
        const matchSize =
          !state.filters.size || product.size === state.filters.size;
        return matchCategory && matchSize;
      }),
  },
  actions: {
    persistCart() {
      localStorage.setItem("cartItems", JSON.stringify(this.cartItems));
    },
    syncCartWithProducts() {
      if (!this.cartItems.length || !this.products.length) {
        return;
      }
      const productMap = new Map(
        this.products.map((product) => [product.id, product])
      );
      this.cartItems = this.cartItems
        .filter((item) => productMap.has(item.product.id))
        .map((item) => {
          const product = productMap.get(item.product.id);
          const stock = getStockValue(product);
          const baseQuantity = Math.max(1, Number(item.quantity) || 1);
          const quantity = stock > 0 ? Math.min(baseQuantity, stock) : baseQuantity;
          return {
            ...item,
            product,
            quantity,
            price: Number(product.price || item.price || 0),
          };
        });
      this.persistCart();
    },
    setProducts(products) {
      this.products = products.map((product) => ({
        ...product,
        image: normalizeImageUrl(product.image),
      }));
      this.syncCartWithProducts();
    },
    setFilters(filters) {
      this.filters = { ...this.filters, ...filters };
    },
    addToCart(product) {
      if (!isInStock(product)) {
        return;
      }
      const existing = this.cartItems.find(
        (item) => item.product.id === product.id
      );
      if (existing) {
        const stock = getStockValue(existing.product);
        if (stock > 0 && existing.quantity >= stock) {
          return;
        }
        const nextQuantity = existing.quantity + 1;
        existing.quantity = stock > 0 ? Math.min(nextQuantity, stock) : nextQuantity;
        this.persistCart();
        return;
      }
      this.cartItems.push({
        product,
        quantity: 1,
        price: Number(product.price || 0),
      });
      this.persistCart();
    },
    updateQuantity(productId, quantity) {
      const item = this.cartItems.find(
        (entry) => entry.product.id === productId
      );
      if (!item) {
        return;
      }
      const nextQuantity = Math.max(1, Number(quantity) || 1);
      const maxStock = getStockValue(item.product);
      if (maxStock <= 0) {
        item.quantity = 1;
      } else {
        item.quantity = Math.min(nextQuantity, maxStock);
      }
      this.persistCart();
    },
    removeFromCart(productId) {
      this.cartItems = this.cartItems.filter(
        (entry) => entry.product.id !== productId
      );
      this.persistCart();
    },
    clearCart() {
      this.cartItems = [];
      this.persistCart();
    },
    setToken(access, refresh) {
      this.token = access;
      localStorage.setItem("token", access);
      if (refresh) {
        localStorage.setItem("refresh", refresh);
      }
    },
    logout() {
      this.user = null;
      this.token = "";
      localStorage.removeItem("token");
      localStorage.removeItem("refresh");
    },
    async login(credentials) {
      const response = await api.post("/auth/token/", credentials);
      this.setToken(response.data.access, response.data.refresh);
    },
    async register(payload) {
      await api.post("/auth/register/", payload);
    },
    async fetchProducts() {
      const response = await api.get("/products/");
      this.products = response.data.map((product) => ({
        ...product,
        image: normalizeImageUrl(product.image),
      }));
      this.syncCartWithProducts();
    },
    async placeOrder() {
      if (!this.cartItems.length) {
        throw new Error("سبد خرید خالی است.");
      }
      const outOfStockItems = this.cartItems.filter(
        (item) => getStockValue(item.product) <= 0
      );
      if (outOfStockItems.length) {
        throw new Error("برخی کالاها ناموجود هستند. سبد خرید را به‌روزرسانی کنید.");
      }
      const insufficientItems = this.cartItems.filter(
        (item) => getStockValue(item.product) < item.quantity
      );
      if (insufficientItems.length) {
        throw new Error("موجودی برخی کالاها کافی نیست.");
      }
      const payload = {
        items: this.cartItems.map((item) => ({
          product: item.product.id,
          quantity: item.quantity,
        })),
      };
      const response = await api.post("/orders/", payload);
      this.clearCart();
      return response.data;
    },
  },
});
