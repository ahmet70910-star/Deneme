import { NextRequest, NextResponse } from 'next/server';
import {
  syncProductsToTrendyol,
  syncProductsToHepsiburada,
  syncOrders
} from '@/lib/marketplace/sync';

export async function POST(request: NextRequest) {
  try {
    const { action, marketplace } = await request.json();

    let result;

    switch (action) {
      case 'sync_products':
        if (marketplace === 'trendyol') {
          result = await syncProductsToTrendyol();
        } else if (marketplace === 'hepsiburada') {
          result = await syncProductsToHepsiburada();
        } else {
          const trendyolResult = await syncProductsToTrendyol();
          const hepsiburadaResult = await syncProductsToHepsiburada();
          result = { trendyol: trendyolResult, hepsiburada: hepsiburadaResult };
        }
        break;

      case 'sync_orders':
        result = await syncOrders();
        break;

      default:
        return NextResponse.json(
          { error: 'Invalid action' },
          { status: 400 }
        );
    }

    return NextResponse.json({
      success: true,
      result
    });
  } catch (error: any) {
    return NextResponse.json(
      { error: error.message },
      { status: 500 }
    );
  }
}
