/**
 * Logger Utility - Evita travamentos por excesso de logs
 * 
 * Uso:
 * import logger from './utils/logger';
 * logger.log('mensagem');  // só loga se DEBUG_MODE=true
 */

const IS_DEBUG = process.env.REACT_APP_DEBUG_MODE === 'true';

const logger = {
  log: (...args) => {
    if (IS_DEBUG) {
      console.log(...args);
    }
  },
  
  warn: (...args) => {
    if (IS_DEBUG) {
      console.warn(...args);
    }
  },
  
  error: (...args) => {
    // Erros sempre logam
    console.error(...args);
  },
  
  info: (...args) => {
    if (IS_DEBUG) {
      console.info(...args);
    }
  },
  
  // Para logs JSON grandes - sempre desabilitado em produção
  json: (label, obj) => {
    if (IS_DEBUG) {
      console.log(label, JSON.stringify(obj, null, 2));
    }
  }
};

export default logger;
