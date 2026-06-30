import React, { useState, useEffect, useCallback, useRef } from 'react';

/**
 * A performance-optimized list component that implements infinite scroll
 * by batching the rendering of a large dataset.
 */
export default function InfiniteList({ 
  items, 
  renderItem, 
  batchSize = 20, 
  className = "", 
  style = {},
  emptyMessage = "No items found."
}) {
  const [visibleCount, setVisibleCount] = useState(batchSize);
  const observerTarget = useRef(null);

  // Reset count when items change (e.g. after filtering)
  useEffect(() => {
    setVisibleCount(batchSize);
  }, [items, batchSize]);

  const handleObserver = useCallback((entries) => {
    const target = entries[0];
    if (target.isIntersecting && visibleCount < items.length) {
      setVisibleCount(prev => Math.min(prev + batchSize, items.length));
    }
  }, [items.length, visibleCount, batchSize]);

  useEffect(() => {
    const observer = new IntersectionObserver(handleObserver, { threshold: 0.1 });
    if (observerTarget.current) {
      observer.current = observer;
      observer.observe(observerTarget.current);
    }
    return () => observer.disconnect();
  }, [handleObserver]);

  const visibleItems = items.slice(0, visibleCount);

  if (items.length === 0) {
    return (
      <div className="glass-panel" style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>
        {emptyMessage}
      </div>
    );
  }

  return (
    <div className={className} style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem', ...style }}>
      {visibleItems.map((item, index) => renderItem(item, index))}
      
      {/* Sentinel element for intersection observer */}
      {visibleCount < items.length && (
        <div 
          ref={observerTarget} 
          style={{ height: '40px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: '0.85rem' }}
        >
          Loading more records…
        </div>
      )}
    </div>
  );
}
