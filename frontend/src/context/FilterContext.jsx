/**
 * Filter Context - Estado global de filtros para el Dashboard
 * Permite compartir filtros entre todos los componentes sin prop drilling
 */
/* eslint-disable react-refresh/only-export-components */
import React, { createContext, useContext, useState, useCallback } from 'react';

const FilterContext = createContext(null);

export function FilterProvider({ children }) {
  const [filters, setFilters] = useState({
    area: '',
    estado: '',
    inicio: '',
    fin: '',
    periodo: '6m', // Para HU8: selector de período
  });

  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const updateFilter = useCallback((key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
  }, []);

  const updateFilters = useCallback((newFilters) => {
    setFilters(prev => ({ ...prev, ...newFilters }));
  }, []);

  const clearFilters = useCallback(() => {
    setFilters({
      area: '',
      estado: '',
      inicio: '',
      fin: '',
      periodo: '6m',
    });
    // Trigger refresh after clearing
    setRefreshTrigger(prev => prev + 1);
  }, []);

  const triggerRefresh = useCallback(() => {
    setRefreshTrigger(prev => prev + 1);
  }, []);

  const value = {
    filters,
    updateFilter,
    updateFilters,
    clearFilters,
    triggerRefresh,
    refreshTrigger,
  };

  return (
    <FilterContext.Provider value={value}>
      {children}
    </FilterContext.Provider>
  );
}

export function useFilters() {
  const context = useContext(FilterContext);
  if (!context) {
    throw new Error('useFilters must be used within a FilterProvider');
  }
  return context;
}

export default FilterContext;
