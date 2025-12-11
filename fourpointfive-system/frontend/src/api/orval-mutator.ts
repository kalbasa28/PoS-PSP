import axios from 'axios';

const instance = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const axiosInstance = async <T = unknown>(
  config: any,
  options?: any
): Promise<T> => {
  const response = await instance({
    ...config,
    ...options,
  });

  return response.data as T;
};

export type ErrorType<Error> = any;
export type BodyType<BodyData> = any;
