import axios, { AxiosInstance } from 'axios';

export const axiosInstance = (): AxiosInstance => {
  return axios.create({
    baseURL: 'http://localhost:8000', // Django dev server
    withCredentials: false, // change this later
  });
};
