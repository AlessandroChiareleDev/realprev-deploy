/**
 * RBAC (Role-Based Access Control) Configuration
 * Política centralizada de controle de acesso por perfil
 */

export const ROLES = {
  ADMIN: 'admin',
  OPERADOR: 'operador',
  CONSULTA: 'consulta',
  USER: 'user'
};

export const PERMISSIONS = {
  CAN_SAVE: 'canSave',
  CAN_EDIT: 'canEdit',
  CAN_CONSULT: 'canConsult',
  CAN_DELETE: 'canDelete',
  CAN_CALCULATE: 'canCalculate',
  CAN_SETTINGS: 'canSettings',
  CAN_ADMIN: 'canAdmin',
  CAN_TABELAS: 'canTabelas'
};

export const DEFAULT_POLICY = {
  [ROLES.ADMIN]: {
    [PERMISSIONS.CAN_SAVE]: true,
    [PERMISSIONS.CAN_EDIT]: true,
    [PERMISSIONS.CAN_CONSULT]: true,
    [PERMISSIONS.CAN_DELETE]: true,
    [PERMISSIONS.CAN_CALCULATE]: true,
    [PERMISSIONS.CAN_SETTINGS]: true,
    [PERMISSIONS.CAN_ADMIN]: true,
    [PERMISSIONS.CAN_TABELAS]: true
  },
  [ROLES.OPERADOR]: {
    [PERMISSIONS.CAN_SAVE]: true,
    [PERMISSIONS.CAN_EDIT]: true,
    [PERMISSIONS.CAN_CONSULT]: true,
    [PERMISSIONS.CAN_DELETE]: false,
    [PERMISSIONS.CAN_CALCULATE]: true,
    [PERMISSIONS.CAN_SETTINGS]: false,
    [PERMISSIONS.CAN_ADMIN]: false,
    [PERMISSIONS.CAN_TABELAS]: false
  },
  [ROLES.CONSULTA]: {
    [PERMISSIONS.CAN_SAVE]: false,
    [PERMISSIONS.CAN_EDIT]: false,
    [PERMISSIONS.CAN_CONSULT]: true,
    [PERMISSIONS.CAN_DELETE]: false,
    [PERMISSIONS.CAN_CALCULATE]: false,
    [PERMISSIONS.CAN_SETTINGS]: false,
    [PERMISSIONS.CAN_ADMIN]: false,
    [PERMISSIONS.CAN_TABELAS]: false
  },
  [ROLES.USER]: {
    [PERMISSIONS.CAN_SAVE]: true,
    [PERMISSIONS.CAN_EDIT]: true,
    [PERMISSIONS.CAN_CONSULT]: true,
    [PERMISSIONS.CAN_DELETE]: false,
    [PERMISSIONS.CAN_CALCULATE]: true,
    [PERMISSIONS.CAN_SETTINGS]: false,
    [PERMISSIONS.CAN_ADMIN]: false,
    [PERMISSIONS.CAN_TABELAS]: false
  }
};

/**
 * Get RBAC policy from localStorage or return default
 */
export const getRbacPolicy = () => {
  try {
    const stored = localStorage.getItem('rbac_policy');
    return stored ? JSON.parse(stored) : DEFAULT_POLICY;
  } catch {
    return DEFAULT_POLICY;
  }
};

/**
 * Get RBAC strict mode setting
 */
export const getRbacStrict = () => {
  try {
    const v = localStorage.getItem('rbac_strict');
    return v === null ? true : JSON.parse(v);
  } catch {
    return true;
  }
};

/**
 * Set RBAC policy in localStorage
 */
export const setRbacPolicy = (policy) => {
  try {
    localStorage.setItem('rbac_policy', JSON.stringify(policy));
    return true;
  } catch {
    return false;
  }
};

/**
 * Set RBAC strict mode
 */
export const setRbacStrict = (strict) => {
  try {
    localStorage.setItem('rbac_strict', JSON.stringify(strict));
    return true;
  } catch {
    return false;
  }
};

/**
 * Decode JWT token to extract role
 */
export const decodeJwtRole = () => {
  try {
    const token = localStorage.getItem('access_token');
    if (!token) return null;
    const parts = token.split('.');
    if (parts.length !== 3) return null;
    const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    );
    const payload = JSON.parse(jsonPayload);
    return payload.role || null;
  } catch {
    return null;
  }
};

/**
 * Get permissions for a specific role
 */
export const getPermissionsForRole = (role) => {
  const policy = getRbacPolicy();
  const rbacStrict = getRbacStrict();
  
  const basePerms = policy[role] || policy[ROLES.USER];
  
  // In non-strict mode, allow most actions by default (except delete for non-admin)
  if (!rbacStrict) {
    return {
      [PERMISSIONS.CAN_SAVE]: true,
      [PERMISSIONS.CAN_EDIT]: true,
      [PERMISSIONS.CAN_CONSULT]: true,
      [PERMISSIONS.CAN_DELETE]: role === ROLES.ADMIN,
      [PERMISSIONS.CAN_CALCULATE]: true,
      [PERMISSIONS.CAN_SETTINGS]: basePerms[PERMISSIONS.CAN_SETTINGS],
      [PERMISSIONS.CAN_ADMIN]: basePerms[PERMISSIONS.CAN_ADMIN]
    };
  }
  
  return basePerms;
};

/**
 * Check if user has specific permission
 */
export const hasPermission = (permission, role = null) => {
  const userRole = role || decodeJwtRole() || ROLES.USER;
  const perms = getPermissionsForRole(userRole);
  return !!perms[permission];
};
