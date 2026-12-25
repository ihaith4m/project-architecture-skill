<?php

namespace Tests\Feature;

use App\Models\Customer;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class CustomerTest extends TestCase
{
    use RefreshDatabase;

    public function test_it_creates_a_customer(): void
    {
        $this->post('/customers', ['name' => 'Sara', 'email' => 'Sara@Example.com'])->assertRedirect();

        $this->assertDatabaseHas('customers', ['name' => 'Sara', 'email' => 'sara@example.com']);
    }

    public function test_it_updates_a_customer(): void
    {
        $customer = Customer::factory()->create();

        $this->put("/customers/{$customer->id}", ['name' => 'Omar', 'email' => 'omar@example.com'])->assertRedirect();

        $this->assertDatabaseHas('customers', ['id' => $customer->id, 'name' => 'Omar']);
    }
}
