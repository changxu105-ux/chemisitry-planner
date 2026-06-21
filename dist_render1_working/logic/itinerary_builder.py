from typing import Dict, Any, List

class ItineraryBuilder:
    """
    Handles the logic of selecting activities and calculating travel between them.
    """

    @staticmethod
    def calculate_travel_times(itinerary: List[Dict]) -> List[str]:
        """
        Calculates travel estimates between sequential activities.
        """
        estimates = []
        for i in range(len(itinerary) - 1):
            loc1 = itinerary[i].get('location', '').lower()
            loc2 = itinerary[i+1].get('location', '').lower()
            
            if not loc1 or not loc2:
                estimates.append("15 mins travel")
            elif loc1 == loc2:
                estimates.append("5-10 min walk")
            else:
                estimates.append("20-25 min transit")
        return estimates

    def build(self, pool: List[Dict], events: List[Dict], shared: List[str], prioritize_outdoor: bool = False, budget_limit: int = 100, avoided: List[str] = None, profile: Any = None) -> List[Dict]:
        """
        Constructs a 3-stop itinerary while staying within budget and respecting avoided activities.
        """
        avoided_list = [a.lower().strip() for a in avoided if a.strip()] if avoided else []
        if len(pool) + len(events) < 1:
            return []
            
        itinerary = []
        used_ids = set()
        current_cost = 0

        def add_to_itinerary(item):
            nonlocal current_cost
            # Final defensive check against avoided activities
            name = str(item.get('name', '') or item.get('title', '')).lower()
            vibe = str(item.get('vibe', 'unknown')).lower()
            atype = str(item.get('type', 'unknown')).lower()
            
            for avoid in avoided_list:
                if avoid in name or avoid in vibe or avoid in atype:
                    return False

            uid = item.get('id') or item.get('title')
            price = item.get('price', 0)
            
            if current_cost + price > budget_limit and len(itinerary) < 3:
                if price > 0:
                    return False

            if uid not in used_ids:
                # Attach justification if profile is provided
                if profile:
                    from .describer import PlanDescriber
                    item['justification'] = PlanDescriber.generate_activity_justification(item, profile)
                
                itinerary.append(item)
                used_ids.add(uid)
                current_cost += price
                return True
            return False

        # Sort pools: Prioritize shared interests first, then price
        def priority_sort(item):
            # Items matching shared interests get priority 0, others 1
            is_shared = 0 if item.get('type') in shared else 1
            return (is_shared, item.get('price', 0))

        pool_sorted = sorted(pool, key=priority_sort)
        events_sorted = sorted(events, key=priority_sort)

        # 1. The Opening
        starts = [p for p in pool_sorted if p['type'] == 'food']
        if prioritize_outdoor:
            starts.sort(key=lambda x: x.get('is_outdoor', False), reverse=True)

        for s in starts:
            if add_to_itinerary(s): break
        
        # 2. The Main Event
        # Since events_sorted and pool_sorted are already prioritized by shared interests, 
        # we pick the best available activity that isn't the opening.
        mains = [e for e in events_sorted if e['type'] != 'food']
        if not mains:
            mains = [p for p in pool_sorted if p.get('type') != 'food']

        if prioritize_outdoor:
            # Re-sort to respect weather while maintaining interest priority
            mains.sort(key=lambda x: (0 if x.get('type') in shared else 1, not x.get('is_outdoor', False)))
        
        for m in mains:
            if len(itinerary) >= 2: break
            add_to_itinerary(m)

        # 3. Fill the gaps
        candidates = events_sorted + pool_sorted
        if prioritize_outdoor:
            candidates.sort(key=lambda x: x.get('is_outdoor', False), reverse=True)

        for candidate in candidates:
            if len(itinerary) >= 3: break
            add_to_itinerary(candidate)
            
        return itinerary