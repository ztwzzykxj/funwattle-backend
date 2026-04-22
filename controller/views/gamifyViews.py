from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import Mascot_Item, Inventory, Profile
from ..serializers import Mascot_ItemSerializer, InventorySerializer


@api_view(['GET'])
def list_shop_items(request):
    """List available mascot items"""
    items = Mascot_Item.objects.all()
    serializer = Mascot_ItemSerializer(items, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def purchase_item(request, profile_id, item_id):
    """Purchase a mascot item"""
    try:
        profile = Profile.objects.get(id=profile_id)
        item = Mascot_Item.objects.get(id=item_id)
        
        # Check if already owned
        if Inventory.objects.filter(profile=profile, mascot_item=item).exists():
            return Response({'error': 'Item already owned'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if enough coins
        if profile.coins < item.price:
            return Response({'error': 'Not enough coins'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Deduct coins and add to inventory
        profile.coins -= item.price
        profile.save()
        
        inventory = Inventory.objects.create(
            profile=profile,
            mascot_item=item,
            equipped=False
        )
        
        serializer = InventorySerializer(inventory)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    except (Profile.DoesNotExist, Mascot_Item.DoesNotExist) as e:
        return Response({'error': f'Object not found: {e}'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def list_inventory(request, profile_id):
    """List inventory for a profile"""
    try:
        profile = Profile.objects.get(id=profile_id)
        inventory = Inventory.objects.filter(profile=profile)
        serializer = InventorySerializer(inventory, many=True)
        return Response(serializer.data)
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT'])
def equip_item(request, profile_id, item_id):
    """Equip a mascot item"""
    try:
        inventory = Inventory.objects.get(profile_id=profile_id, mascot_item_id=item_id)
        
        # Unequip other items of the same type
        item_type = inventory.mascot_item.item_type
        Inventory.objects.filter(
            profile_id=profile_id,
            mascot_item__item_type=item_type
        ).update(equipped=False)
        
        # Equip this item
        inventory.equipped = True
        inventory.save()
        
        serializer = InventorySerializer(inventory)
        return Response(serializer.data)
    except Inventory.DoesNotExist:
        return Response({'error': 'Item not in inventory'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT'])
def unequip_item(request, profile_id, item_id):
    """Unequip a mascot item"""
    try:
        inventory = Inventory.objects.get(profile_id=profile_id, mascot_item_id=item_id)
        inventory.equipped = False
        inventory.save()
        
        serializer = InventorySerializer(inventory)
        return Response(serializer.data)
    except Inventory.DoesNotExist:
        return Response({'error': 'Item not in inventory'}, status=status.HTTP_404_NOT_FOUND)
